import unittest

from tools.lb import yamlish


class YamlishTest(unittest.TestCase):
    def test_reads_scalars_lists_and_claims(self):
        text = (
            "# card\n"
            "id: KEEL-1\n"
            "tags: [money, contract]\n"
            "labels: []\n"
            'epic: ""\n'
            "claims:\n"
            "  - by: ana\n"
            "    session: s1\n"
            "    front: F1\n"
            '    until: "2026-12-13T10:00:00-03:00"\n'
        )
        data = yamlish.loads(text)
        self.assertEqual(data["id"], "KEEL-1")
        self.assertEqual(data["tags"], ["money", "contract"])
        self.assertEqual(data["labels"], [])
        self.assertEqual(data["epic"], "")
        self.assertEqual(data["claims"][0]["front"], "F1")
        self.assertEqual(data["claims"][0]["until"], "2026-12-13T10:00:00-03:00")

    def test_roundtrips_hard_title(self):
        data = {"title": 'Taxa "zero": R$ 10 # ação, já', "back": "a\\b"}
        self.assertEqual(yamlish.loads(yamlish.dumps(data, ["title"])), data)

    def test_roundtrips_claims_and_empty_values(self):
        data = {
            "id": "KEEL-1",
            "epic": "",
            "tags": ["a", "b"],
            "claims": [{"by": "x", "until": "2026-12-13T10:00:00-03:00"}],
        }
        self.assertEqual(yamlish.loads(yamlish.dumps(data, ["id"])), data)

    def test_roundtrips_url_list_items(self):
        url = "https://github.com/orla-bank/x/pull/1?a=1&b=2#frag"
        data = {"evidence": [url, "https://github.com/orla-bank/y/pull/2"]}
        text = yamlish.dumps(data, [])
        self.assertEqual(text, "evidence: [%s, https://github.com/orla-bank/y/pull/2]\n" % url)
        self.assertEqual(yamlish.loads(text), data)

    def test_rejects_list_items_that_cannot_be_plain(self):
        for bad in ["", " a", "a,b", "[a]", '"a', "{a"]:
            with self.subTest(bad=bad):
                with self.assertRaises(yamlish.YamlishError):
                    yamlish.dumps({"x": [bad]}, [])

    def test_rejects_nested_map(self):
        with self.assertRaises(yamlish.YamlishError) as ctx:
            yamlish.loads("a:\n  b: c")
        self.assertEqual(ctx.exception.line, 2)

    def test_dumps_follows_key_order(self):
        out = yamlish.dumps({"b": "1", "c": "3", "a": "2"}, ["a", "b"])
        self.assertEqual(out, "a: 2\nb: 1\nc: 3\n")


if __name__ == "__main__":
    unittest.main()
