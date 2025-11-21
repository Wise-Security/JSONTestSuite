#!/usr/bin/env python3

from dataclasses import dataclass
from enum import Enum
from os import listdir
from time import strftime
from typing import Optional
from itertools import product
import click
import json
import logging
import csv
import multiprocessing
import os
import os.path
import subprocess
import sys

BASE_DIR            = os.path.dirname(os.path.realpath(__file__))
PARSERS_DIR         = os.path.join(BASE_DIR, "parsers")
TEST_CASES_DIR_PATH = os.path.join(BASE_DIR, "test_parsing")
RESULTS_DIR_PATH    = os.path.join(BASE_DIR, "results")
RESULTS_FILENAME    = "results.csv"
RESULTS_FILE_PATH   = os.path.join(RESULTS_DIR_PATH, RESULTS_FILENAME)

INVALID_BINARY_FORMAT = 8
BAD_CPU_TYPE = 86

@dataclass
class Parser:
    name : str
    container : str

    def __str__(self):
        return self.name

@dataclass
class TestParse:
    name : str

    @property
    def implementation_decide(self) -> bool:
        return self.name[0] == 'i'
    @property
    def should_have_passed(self) -> bool:
        return self.name[0] == 'y'
    @property
    def should_have_failed(self) -> bool:
        return self.name[0] == 'n'

class ParseResult(Enum):
    OK                  = "OK"
    SHOULD_HAVE_FAILED  = "SHOULD_HAVE_FAILED"
    SHOULD_HAVE_PASSED  = "SHOULD_HAVE_PASSED"
    CRASH               = "CRASH"
    IMPLEMENTATION_FAIL = "IMPLEMENTATION_FAIL"
    IMPLEMENTATION_PASS = "IMPLEMENTATION_PASS"
    TIMEOUT             = "TIMEOUT"

@dataclass
class ResultEntry:
    parser : Parser
    test   : TestParse
    result : ParseResult

    @property
    def result_line(self) -> str:
        return f"{self.parser.name}\t{self.result.name}\t{self.test.name}"

def load_parsers(parsers_dir:str) -> [Parser]:
    return [Parser(name.lower()[5:],
            f"wisesecurity/{name.lower()}")
            for name in os.listdir(parsers_dir)
            if os.path.isdir(os.path.join(parsers_dir, name))
            and name.startswith("test_")]

def execute_test(parser:Parser, test:TestParse) -> ParseResult:
    logging.debug("subprocess: %r %r", parser, test)
    try:
        status = subprocess.call([
                    "sudo",
                    "docker",
                    "run",
                    "--rm",
                    "-v",
                    f"{TEST_CASES_DIR_PATH}:/workspace:ro",
                    f"{parser.container}",
                    test.name
                ],
                stdin=None,
                stdout=None,
                stderr=subprocess.STDOUT,
                timeout=10)
    except subprocess.TimeoutExpired:
        return ParseResult.TIMEOUT

    if status != 0 and status != 1:
        return ParseResult.CRASH

    if test.implementation_decide:
        if status == 0:
            return ParseResult.IMPLEMENTATION_PASS
        else:
            return ParseResult.IMPLEMENTATION_FAIL

    if test.should_have_passed and status != 0:
        return ParseResult.SHOULD_HAVE_PASSED
    elif test.should_have_failed and status == 0:
        return ParseResult.SHOULD_HAVE_FAILED
    else:
        return ParseResult.OK

def run_task(task: tuple[Parser, TestParse]) -> ResultEntry:
    """Execute a single parser-test task and return its result"""
    parser, test = task
    result = execute_test(parser, test)
    return ResultEntry(parser, test, result)

def discover_tests(test_dir: str, restrict_to_path: Optional[str] = None) -> list[TestParse]:
    """Walk test_dir for .json files, optionally filter by path."""
    tests: list[TestParse] = []
    basename_filter = os.path.basename(restrict_to_path) if restrict_to_path else None
    for root, _, files in os.walk(test_dir):
        for fname in files:
            if not fname.endswith('.json'):
                continue
            if basename_filter and fname != basename_filter:
                continue
            tests.append(TestParse(name=fname))
    tests.sort(key=lambda t: t.name)
    logging.debug("Discovered %d tests in %s", len(tests), test_dir)
    return tests

def parse_results(results_dir: str) -> tuple[dict, dict]:
    """Parse results.txt in results_dir into by_file and by_parser maps."""
    # Read CSV results and build by_file and by_parser maps
    by_file: dict[str, dict[str, str]] = {}
    by_parser: dict[str, dict[str, str]] = {}
    import csv
    path = os.path.join(results_dir, RESULTS_FILENAME)
    with open(path, newline='') as csvfile:
        reader = csv.reader(csvfile)
        for parser, result, test in reader:
            by_file.setdefault(test, {})[parser] = result
            by_parser.setdefault(parser, {})[test] = result
    return by_file, by_parser

def generate_report(report_path: str, by_file: dict, by_parser: dict, keep_pruned: bool) -> None:
    """Generate HTML report at report_path based on parsed results."""
    # Generate a basic HTML table report
    tests = sorted(by_file.keys())
    parsers = sorted(by_parser.keys())
    title = 'JSON Parsing Tests'
    if keep_pruned:
        title += ' (Pruned)'
    # Build HTML
    lines = []
    lines.append('<!DOCTYPE html>')
    lines.append('<html><head><meta charset="utf-8"><title>%s</title></head><body>' % title)
    lines.append('<h1>%s</h1>' % title)
    lines.append('<table border="1"><tr><th>Test</th>')
    for parser in parsers:
        lines.append('<th>%s</th>' % parser)
    lines.append('</tr>')
    for test in tests:
        lines.append('<tr><td>%s</td>' % test)
        for parser in parsers:
            status = by_file.get(test, {}).get(parser, '')
            lines.append('<td>%s</td>' % status)
        lines.append('</tr>')
    lines.append('</table></body></html>')
    # Write out
    with open(report_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))

def worker_run_task(task):
    result = run_task(task)
    WORKER_WRITER.writerow([result.parser.name, result.result.name,
        result.test.name])
    WORKER_FILE.flush()

@click.command()
@click.argument('restrict_to_path', required=False,
        type=click.Path(exists=True, dir_okay=False))
@click.option('-f', '--filter', 'filter_names', multiple=True,
              help='Parser name to include (repeatable)')
@click.option('-k', '--jobs', type=int, default=1,
              help='Number of parallel worker processes')
@click.option('-v', '--verbose', is_flag=True, help='Enable verbose logging')
def main(restrict_to_path, filter_names, jobs, verbose):
    """Run parsing tests and generate HTML reports."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(stream=sys.stderr, level=level,
                        format='%(levelname)s: %(message)s')
    logging.debug("Args: restrict_to_path=%s, filter_names=%s, jobs=%d",
            restrict_to_path, filter_names, jobs)
    # ensure results directory exists
    logging.info("Ensuring results directory: %s", RESULTS_DIR_PATH)
    os.makedirs(RESULTS_DIR_PATH, exist_ok=True)

    # Discover tests and parsers
    tests = discover_tests(TEST_CASES_DIR_PATH, restrict_to_path)
    parsers = load_parsers(PARSERS_DIR)
    logging.info("Discovered %d parsers in path: %s", len(parsers), PARSERS_DIR)
    # Filter parsers by name if provided
    if filter_names:
        parsers = [p for p in parsers if p.name in filter_names]
        logging.info("Got %d parsers after filtering", len(parsers))

    # Run tests with multiprocessing
    tasks = product(parsers, tests)
    logging.info("Running %d tasks with %d workers", len(parsers)*len(tests), jobs)
    # Write results to CSV; when parallel, each worker writes to its own temp file
    if jobs > 1:
        import tempfile

        def init_worker():
            # prepare a temporary file for this worker process
            tmpf = tempfile.NamedTemporaryFile(
                mode='w', newline='', delete=False,
                prefix='worker_', suffix='.csv'
            )
            global WORKER_FILE, WORKER_WRITER
            WORKER_FILE = tmpf
            WORKER_WRITER = csv.writer(WORKER_FILE)

        # dispatch tasks across worker processes
        pool = multiprocessing.Pool(processes=jobs, initializer=init_worker)
        for _ in pool.imap_unordered(worker_run_task, tasks):
            pass
        pool.close()
        pool.join()

        # merge worker files into final CSV by copying raw bytes
        import shutil
        with open(RESULTS_FILE_PATH, 'wb') as out_file:
            for fname in os.listdir("/tmp"):
                if not (fname.startswith('worker_') and fname.endswith('.csv')):
                    continue
                path = os.path.join("/tmp", fname)
                logging.debug("Merging file %s", path)
                with open(path, 'rb') as in_file:
                    shutil.copyfileobj(in_file, out_file)
                os.remove(path)
    else:
        # single-process: write directly
        with open(RESULTS_FILE_PATH, 'w', newline='') as csvfile:
            writer = csv.writer(csvfile)
            for task in tasks:
                entry = run_task(task)
                writer.writerow([entry.parser.name, entry.result.name, entry.test.name])
                logging.debug(entry.result_line)
    # Parse results and generate reports
    logging.info("Parsing results and generating reports")
    by_file, by_parser = parse_results(RESULTS_DIR_PATH)
    generate_report(os.path.join(RESULTS_DIR_PATH, 'parsing.html'), by_file, by_parser, False)
    generate_report(os.path.join(RESULTS_DIR_PATH, 'parsing_pruned.html'), by_file, by_parser, True)

if __name__ == '__main__':
    main()
