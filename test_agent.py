import unittest
from agent import Agent, load_records, risk

class AgentTests(unittest.TestCase):
    def setUp(self):
        self.agent = Agent()

    def test_records_are_unique(self):
        rows = load_records()
        self.assertEqual(len(rows), len({r["id"] for r in rows}))

    def test_priority_queue(self):
        result = self.agent.ask("Which roads are highest priority?")
        self.assertEqual(result["tool"], "priority_queue")
        self.assertEqual(result["sources"][0]["id"], "P-103")
        self.assertTrue(all(r["status"] == "Open" for r in result["sources"]))
        scores = [r["score"] for r in result["sources"]]
        self.assertEqual(scores, sorted(scores, reverse=True))

    def test_lookup(self):
        result = self.agent.ask("Tell me about P-103")
        self.assertEqual(result["tool"], "asset_lookup")
        self.assertEqual(result["sources"][0]["road"], "River Road")

    def test_missing_id(self):
        self.assertEqual(self.agent.ask("P-999")["sources"], [])

    def test_retrieval(self):
        result = self.agent.ask("standing water")
        self.assertEqual(result["tool"], "tfidf_retrieval")
        self.assertIn("P-107", [r["id"] for r in result["sources"]])
        self.assertIn(result["sources"][0]["id"], result["answer"])

    def test_unknown_question(self):
        result = self.agent.ask("mars telescope")
        self.assertEqual(result["sources"], [])
        self.assertIn("No relevant evidence", result["answer"])

    def test_summary(self):
        result = self.agent.ask("dataset summary")
        self.assertIn("7 open and 1 closed", result["answer"])
        self.assertEqual(len(result["sources"]), 8)

    def test_invalid_question(self):
        for q in (None, [], "", "  ", "a"*501):
            with self.subTest(q=q), self.assertRaises(ValueError):
                self.agent.ask(q)

    def test_score_range(self):
        self.assertEqual(risk({"condition": 1, "traffic": 5}), 25)
        self.assertEqual(risk({"condition": 5, "traffic": 1}), 5)

    def test_empty_dataset(self):
        agent = Agent([])
        self.assertEqual(agent.ask("summary")["sources"], [])
        self.assertEqual(agent.ask("priority")["sources"], [])
        self.assertEqual(agent.ask("standing water")["sources"], [])

if __name__ == "__main__":
    unittest.main()
