import unittest
from pathlib import Path

import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

import build  # noqa: E402


class ValidateDomainTests(unittest.TestCase):
    def test_valid_domains_pass(self):
        for domain in ["ad.mi.com", "api.ad.xiaomi.com", "a-b.example123.co"]:
            build.validate_domain(domain)

    def test_rejects_non_ascii_market_typo(self):
        with self.assertRaises(ValueError):
            build.validate_domain("f1市场.xiaomi.com")

    def test_rejects_space_and_missing_separator(self):
        for bad in [
            "b.netcheck gallery.pandora.xiaomi.com",
            "127.0.0.1gvod.aiseejapp.atianqi.com",
            "example.com other.com",
        ]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    build.parse_rule_lines([bad], "test")

    def test_rejects_localhost_and_single_label(self):
        for bad in ["localhost", "localhost.localdomain", "intranet"]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    build.validate_domain(bad)

    def test_rejects_bad_labels(self):
        for bad in ["-bad.example.com", "bad-.example.com", "a..example.com", "EXAMPLE.com", "127.0.0.1gvod.xiaomi.com"]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    build.validate_domain(bad)


class GroupValidationTests(unittest.TestCase):
    def test_cross_group_overlap_rejected(self):
        groups = {"core": [("ad.example.com", "s")], "tracking": [("ad.example.com", "s")]}
        with self.assertRaises(ValueError):
            build.validate_groups(groups, [])

    def test_allowlist_overlap_rejected(self):
        groups = {"core": [("api.io.mi.com", "s")]}
        allow = [("api.io.mi.com", "s")]
        with self.assertRaises(ValueError):
            build.validate_groups(groups, allow)

    def test_repository_rules_and_outputs_are_consistent(self):
        groups = {name: build.read_rule_file(path) for name, path in build.GROUP_FILES.items()}
        allow = build.read_rule_file(build.RULES_DIR / "allowlist.txt")
        build.validate_groups(groups, allow)
        full_domains = set(build.domains_for_profile(groups, "full"))
        allow_domains = {d for d, _ in allow}
        self.assertFalse(full_domains & allow_domains)
        for domain in build.PROTECTED_NAMES:
            self.assertNotIn(domain, full_domains)

        expected = build.collect_expected()
        self.assertEqual(expected[build.ROOT / "Hosts"], expected[build.ROOT / "dist" / "hosts-core.txt"])
        for path, text in expected.items():
            if path.name == "Hosts" or path.parent.name == "dist":
                for line in text.splitlines():
                    s = line.strip()
                    if not s or s.startswith(("#", "!")):
                        continue
                    self.assertTrue(s.isascii(), f"生效规则行必须是纯 ASCII：{path} -> {s}")
                    if path.name == "Hosts" or path.name.startswith("hosts-"):
                        parts = s.split()
                        self.assertEqual(2, len(parts))
                        self.assertIn(parts[0], ("127.0.0.1", "::1"))


if __name__ == "__main__":
    unittest.main()
