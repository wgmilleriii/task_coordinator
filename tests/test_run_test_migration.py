import unittest

def parse_pending(result):
    if result.get("truncated"):
        raise RuntimeError("Status check failed: server returned truncated result")
    if "pending" in result and isinstance(result["pending"], list):
        return result["pending"]
    elif "status" in result and isinstance(result["status"], list):
        return [row["migration"] for row in result["status"] if not row.get("applied")]
    else:
        raise RuntimeError("Status check failed: server result missing 'pending' and 'status' keys")

class TestRunTestMigrationParsing(unittest.TestCase):
    def test_structured_pending_list(self):
        result = {"pending": ["1065_test.sql", "1066_test.sql"]}
        self.assertEqual(parse_pending(result), ["1065_test.sql", "1066_test.sql"])

    def test_structured_pending_empty(self):
        result = {"pending": []}
        self.assertEqual(parse_pending(result), [])

    def test_legacy_status_list(self):
        result = {
            "status": [
                {"migration": "1064_applied.sql", "applied": True},
                {"migration": "1065_pending.sql", "applied": False},
            ]
        }
        self.assertEqual(parse_pending(result), ["1065_pending.sql"])

    def test_fails_closed_on_truncated(self):
        result = {"truncated": True, "summary": "some-truncated-string"}
        with self.assertRaises(RuntimeError) as ctx:
            parse_pending(result)
        self.assertIn("truncated", str(ctx.exception))

    def test_fails_closed_on_missing_keys(self):
        result = {"unexpected_key": 123}
        with self.assertRaises(RuntimeError) as ctx:
            parse_pending(result)
        self.assertIn("missing", str(ctx.exception))

if __name__ == "__main__":
    unittest.main()
