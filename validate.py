import json, time
from result_output import ResultOutput
import importlib.util
import importlib
import sys, re, os
from pprint import pprint
import subprocess


class Activity:
    test_passed = "Test Passed"
    test_failed = "Test Failed"

    def _get_rolebindings_in_namespace(self, namespace):
        """
        Returns list of rolebindings in the given namespace using oc CLI.
        """
        try:
            cmd = ["oc", "get", "rolebinding", "-n", namespace, "-o", "json"]
            result = subprocess.run(cmd, capture_output=True, text=True, check=True)
            rb_data = json.loads(result.stdout)
            return rb_data.get("items", [])
        except subprocess.CalledProcessError as e:
            return []
        except json.JSONDecodeError:
            return []

    def testcase_check_rolebinding_exists_for_user(self, session, test_object):
        testcase_description = "Check if RoleBinding exists for the user in the specific namespace"
        reference = "https://docs.openshift.com/container-platform/4.14/authentication/using-rbac.html"
        expected = "RoleBinding exists for the given user in the target namespace"
        actual = "RoleBinding not found for the given user in the target namespace"
        marks = 50  # You can adjust marks as needed

        test_object.update_pre_result(testcase_description, expected)

        namespace = "my-namespace"   # <-- Replace with actual namespace
        username = "test"            # <-- Replace with the user created in the lab

        try:
            rolebindings = self._get_rolebindings_in_namespace(namespace)
            for rb in rolebindings:
                subjects = rb.get("subjects", [])
                for subj in subjects:
                    if subj.get("kind") == "User" and subj.get("name") == username:
                        actual = f"RoleBinding '{rb['metadata']['name']}' exists for user '{username}' in namespace '{namespace}'"
                        return test_object.update_result(1, expected, actual, self.test_passed, "N/A", marks)

            return test_object.update_result(0, expected, actual, self.test_failed, reference, marks)

        except Exception as e:
            return test_object.update_result(0, expected, actual, self.test_failed, reference, marks)


def start_tests(args):
    args = args.replace("{", "")
    args = args.replace("}", "")
    args = args.split(":")
    args = {"token": args[1]}
    args = json.dumps(args)
    if "result_output" not in sys.modules:
        importlib.import_module("result_output")
    else:
        importlib.reload(sys.modules["result_output"])

    test_object = ResultOutput(args, Activity)
    challenge_test = Activity()

    challenge_test.testcase_check_rolebinding_exists_for_user(None, test_object)

    result = json.dumps(test_object.result_final())
    print(json.loads(result))


def main():
    args = sys.argv[1]
    start_tests(args)


if __name__ == "__main__":
    main()
