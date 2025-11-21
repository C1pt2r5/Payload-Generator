#!/usr/bin/env python3
"""
Test runner for all payload generator tests.

Runs unit tests, integration tests, and end-to-end tests with comprehensive reporting.
"""

import unittest
import sys
import os
import time
from io import StringIO

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

# Import test modules
from test_generators import *
from test_ui_integration import *
from test_end_to_end import *


class TestResult:
    """Custom test result class for detailed reporting."""
    
    def __init__(self):
        self.tests_run = 0
        self.failures = []
        self.errors = []
        self.skipped = []
        self.success_count = 0
        self.start_time = None
        self.end_time = None
    
    def start_test_run(self):
        """Mark the start of test run."""
        self.start_time = time.time()
    
    def stop_test_run(self):
        """Mark the end of test run."""
        self.end_time = time.time()
    
    def add_success(self, test):
        """Add a successful test."""
        self.success_count += 1
    
    def add_failure(self, test, traceback):
        """Add a failed test."""
        self.failures.append((test, traceback))
    
    def add_error(self, test, traceback):
        """Add an error test."""
        self.errors.append((test, traceback))
    
    def add_skip(self, test, reason):
        """Add a skipped test."""
        self.skipped.append((test, reason))
    
    def get_duration(self):
        """Get test run duration."""
        if self.start_time and self.end_time:
            return self.end_time - self.start_time
        return 0
    
    def was_successful(self):
        """Check if all tests passed."""
        return len(self.failures) == 0 and len(self.errors) == 0


def run_test_suite(test_classes, suite_name):
    """
    Run a test suite and return results.
    
    Args:
        test_classes: List of test classes to run
        suite_name: Name of the test suite
        
    Returns:
        TestResult object with results
    """
    print(f"\n{'='*60}")
    print(f"Running {suite_name}")
    print(f"{'='*60}")
    
    # Create test suite
    suite = unittest.TestSuite()
    for test_class in test_classes:
        tests = unittest.TestLoader().loadTestsFromTestCase(test_class)
        suite.addTests(tests)
    
    # Run tests with custom result tracking
    stream = StringIO()
    runner = unittest.TextTestRunner(stream=stream, verbosity=2)
    
    start_time = time.time()
    result = runner.run(suite)
    end_time = time.time()
    
    # Print results
    print(f"Tests run: {result.testsRun}")
    print(f"Failures: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print(f"Skipped: {len(result.skipped)}")
    print(f"Duration: {end_time - start_time:.2f} seconds")
    
    if result.failures:
        print(f"\nFailures:")
        for test, traceback in result.failures:
            print(f"  - {test}: {traceback.split('AssertionError:')[-1].strip()}")
    
    if result.errors:
        print(f"\nErrors:")
        for test, traceback in result.errors:
            print(f"  - {test}: {traceback.split('Exception:')[-1].strip()}")
    
    return result


def main():
    """Main test runner function."""
    print("Payload Generator Test Suite")
    print("=" * 60)
    
    overall_start_time = time.time()
    all_results = []
    
    # Define test suites
    test_suites = [
        {
            'name': 'Unit Tests (Payload Generators)',
            'classes': [
                TestSQLInjectionGenerator,
                TestXSSGenerator,
                TestAccessBypassGenerator,
                TestBypass404Generator,
                TestBrokenAccessControlGenerator,
                TestOWASPTop10Generator,
                TestIntensityFiltering,
                TestCustomParameterSubstitution
            ]
        },
        {
            'name': 'Integration Tests (UI Components)',
            'classes': [
                TestUIIntegration,
                TestAppIntegration,
                TestPerformanceIntegration
            ]
        },
        {
            'name': 'End-to-End Tests (Complete Workflows)',
            'classes': [
                TestEndToEndWorkflows,
                TestPerformanceRequirements,
                TestErrorHandlingScenarios,
                TestRealWorldScenarios
            ]
        }
    ]
    
    # Run each test suite
    for suite_info in test_suites:
        try:
            result = run_test_suite(suite_info['classes'], suite_info['name'])
            all_results.append((suite_info['name'], result))
        except Exception as e:
            print(f"Error running {suite_info['name']}: {e}")
            # Create a dummy failed result
            failed_result = unittest.TestResult()
            failed_result.errors.append((suite_info['name'], str(e)))
            all_results.append((suite_info['name'], failed_result))
    
    # Overall summary
    overall_end_time = time.time()
    total_duration = overall_end_time - overall_start_time
    
    print(f"\n{'='*60}")
    print("OVERALL TEST SUMMARY")
    print(f"{'='*60}")
    
    total_tests = 0
    total_failures = 0
    total_errors = 0
    total_skipped = 0
    
    for suite_name, result in all_results:
        total_tests += result.testsRun
        total_failures += len(result.failures)
        total_errors += len(result.errors)
        total_skipped += len(result.skipped)
        
        status = "PASS" if result.wasSuccessful() else "FAIL"
        print(f"{suite_name}: {status} ({result.testsRun} tests)")
    
    print(f"\nTotal Tests: {total_tests}")
    print(f"Passed: {total_tests - total_failures - total_errors}")
    print(f"Failed: {total_failures}")
    print(f"Errors: {total_errors}")
    print(f"Skipped: {total_skipped}")
    print(f"Total Duration: {total_duration:.2f} seconds")
    
    # Performance summary
    print(f"\nPerformance Summary:")
    print(f"- Average test duration: {total_duration / max(total_tests, 1):.3f} seconds")
    
    # Success rate
    success_rate = ((total_tests - total_failures - total_errors) / max(total_tests, 1)) * 100
    print(f"- Success rate: {success_rate:.1f}%")
    
    # Final result
    overall_success = total_failures == 0 and total_errors == 0
    
    if overall_success:
        print(f"\n🎉 ALL TESTS PASSED! 🎉")
        print("The payload generator application is ready for use.")
    else:
        print(f"\n❌ SOME TESTS FAILED")
        print("Please review the failures and errors above.")
    
    return 0 if overall_success else 1


if __name__ == '__main__':
    try:
        exit_code = main()
        sys.exit(exit_code)
    except KeyboardInterrupt:
        print("\n\nTest run interrupted by user.")
        sys.exit(1)
    except Exception as e:
        print(f"\nUnexpected error during test run: {e}")
        sys.exit(1)