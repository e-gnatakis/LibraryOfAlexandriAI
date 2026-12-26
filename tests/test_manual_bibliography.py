"""Offline generic manual metadata intake; no provider calls."""
import copy
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import patch
from jsonschema import ValidationError

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"scripts"))
import manual_bibliography as m
import paper_inbox as p

BASE=ROOT/"examples/manual-bibliography"


class ManualBibliographyTests(unittest.TestCase):
    def setUp(self):
        self.raw=(BASE/"count-catcher-v1.json").read_bytes()
        self.note=json.loads(self.raw)

    def test_actual_official_metadata_manual_candidate(self):
        with patch.object(p,"fetch") as fetch:
            result=json.loads(m.build([self.raw]))
            fetch.assert_not_called()
        row=result["papers"][0]
        self.assertEqual(row["identity"],"arxiv:2610.36196v1")
        self.assertEqual(row["status"],"DISCOVERED")
        self.assertEqual(row["calculation_status"],"NOT_PERFORMED")
        self.assertIsNone(row["claim_status"])
        self.assertEqual(row["observations"][0]["declared_doi"],"10.48550/arxiv.2610.36196")
        self.assertEqual(row["observations"][0]["date_events"],[{"event":"version_submitted","value":"2026-10-26T19:34:36Z"}])
        self.assertEqual(result["source_declared_doi_links"],[{"arxiv_id":"arxiv:2610.36196v1",
            "doi_id":"doi:10.48550/arxiv.2610.36196","relationship":"manual-source-declared-doi",
            "publication_equivalence_inferred":False}])
        for key in ("api_observation","network_used","source_authenticated","raw_response_retained",
                    "fulltext_retrieved","scientific_review_performed","registry_mutated","canonical_promotion_authorized","watermark_advanced"):
            self.assertIs(result[key],False)

    def test_exact_dedup_versions_and_title_collisions(self):
        v2=copy.deepcopy(self.note)
        v2["identity"]="arxiv:2610.36196v2"
        v2["source"]["url"]="https://arxiv.org/abs/2610.36196v2"
        other=copy.deepcopy(self.note)
        other["identity"]="arxiv:2610.00001v1"
        other["source"]["url"]="https://arxiv.org/abs/2610.00001v1"
        other["declared_doi"]=None
        raws=[self.raw,p.encoded(v2),self.raw,p.encoded(other)]
        result=json.loads(m.build(raws))
        self.assertEqual(m.build(raws),m.build(list(reversed(raws))))
        self.assertEqual([x["identity"] for x in result["papers"]],
                         ["arxiv:2610.00001v1","arxiv:2610.36196v1","arxiv:2610.36196v2"])
        self.assertEqual(len(result["papers"][1]["observations"]),1)
        self.assertEqual(len(result["source_declared_doi_links"]),2)
        self.assertTrue(all(not x["publication_equivalence_inferred"] for x in result["source_declared_doi_links"]))

    def test_doi_case_conflicts_preserve_event_and_provenance(self):
        note=copy.deepcopy(self.note)
        note.update(identity="doi:10.1234/Example-A",kind="journal-article",declared_doi=None,
                    date_events=[{"event":"original_issue","value":"1967"},{"event":"published_online","value":"2012-04-10"}])
        note["source"].update(role="publisher-metadata",url="https://example.invalid/title")
        note["rights"]={"declaration":None,"url":None}
        lower=copy.deepcopy(note);lower["identity"]="doi:10.1234/example-a"
        self.assertEqual(m.build([p.encoded(note)]),m.build([p.encoded(note),p.encoded(lower)]))
        conflict=copy.deepcopy(lower);conflict["date_events"][0]["value"]="1968"
        conflict["source"]["url"]="https://example.invalid/other"
        row=json.loads(m.build([p.encoded(note),p.encoded(conflict)]))["papers"][0]
        self.assertEqual(row["conflicting_metadata"],{"date:original_issue":["1967","1968"]})
        self.assertEqual(len(row["observations"]),2)
        self.assertEqual(row["identity"],"doi:10.1234/example-a")

    def test_fail_closed_and_bounds(self):
        changes=[
            lambda n:n.update(identity="arxiv:2610.36196"),
            lambda n:n["source"].update(url="https://arxiv.org/abs/2610.36196v2"),
            lambda n:n["source"].update(role="publisher-metadata",url="https://arxiv.org/abs/2610.36196v2"),
            lambda n:n["source"].update(role="publisher-metadata"),
            lambda n:(n.update(identity="doi:10.48550/arxiv.2610.36196"),n["source"].update(role="publisher-metadata")),
            lambda n:n["source"].update(role="publisher-metadata",url="https://www.arxiv.org/abs/2610.36196v2"),
            lambda n:n["source"].update(method="api"),
            lambda n:n["source"].update(observed_utc="2026-10-01T00:00:00Z"),
            lambda n:n["date_events"].append({"event":"version_submitted","value":"2026-10-26T19:34:36Z"}),
            lambda n:n["rights"].update(url=None),
            lambda n:n.update(canonical_promotion_authorized=True),
            lambda n:n.update(title="hidden\u202econtrol"),
            lambda n:n["source"].update(url="file:///secret"),
            lambda n:n.update(fulltext="hidden full text"),
        ]
        for change in changes:
            altered=copy.deepcopy(self.note);change(altered)
            with self.assertRaises((ValueError,TypeError,ValidationError)):
                m.build([p.encoded(altered)])
        for raws in ([],[self.raw]*21,[b" "*32769],[b'{"format":"x","format":"y"}']):
            with self.assertRaises((ValueError,ValidationError)):
                m.build(raws)


if __name__=="__main__": unittest.main()
