import csv
from collections import defaultdict
from fractions import Fraction
import json
from pathlib import Path
import subprocess
import sys
import unittest
import tempfile
import io
from statistics import median

ROOT=Path(__file__).resolve().parents[1]
SCRIPT=ROOT/"scripts/analyze_palmer_penguin_mass.py"
DATA=ROOT/"data/palmer-penguins"

class PalmerMassTest(unittest.TestCase):
    def test_exact_published_sample_and_independent_means(self):
        actual=subprocess.check_output([sys.executable,"-B",str(SCRIPT)])
        self.assertEqual(actual,(DATA/"result.json").read_bytes())
        result=json.loads(actual)
        self.assertEqual(result["source_rows"],344)
        self.assertEqual(result["complete_rows"],333)
        self.assertFalse(result["population_inference"])
        groups=defaultdict(list)
        missing=defaultdict(lambda:[0,0,0,0])
        with (DATA/"penguins_raw.csv").open(newline="") as stream:
            for row in csv.DictReader(stream):
                a,b=row["Sex"]=="NA",row["Body Mass (g)"]=="NA"
                for i,flag in enumerate((a,b,a and b,a or b)):missing[row["Species"]][i]+=flag
                if not (a or b):
                    groups[row["Species"],row["Sex"]].append(int(row["Body Mass (g)"]))
        for case in result["species"]:
            female,male=(groups[case["species"],sex] for sex in ("FEMALE","MALE"))
            # Independent integer cross-product of means, without computing individual mean fractions first.
            delta=Fraction(sum(male)*len(female)-sum(female)*len(male),len(male)*len(female))
            self.assertEqual(Fraction(case["male_minus_female_mean_g"]),delta)
            self.assertEqual(case["included_rows"],len(female)+len(male))
            self.assertEqual(Fraction(case["male_minus_female_median_g"]),Fraction(median(male)-median(female)))
            self.assertEqual([case[k] for k in ("missing_sex","missing_mass","missing_both","excluded_rows")],
                             missing[case["species"]])

    def test_duplicate_and_malformed_selected_values_rejected(self):
        sys.path.insert(0,str(ROOT/"scripts"))
        from analyze_palmer_penguin_mass import parse
        rows=list(csv.DictReader((DATA/"penguins_raw.csv").read_text().splitlines()))
        def raw(records):
            out=io.StringIO();w=csv.DictWriter(out,fieldnames=rows[0].keys());w.writeheader();w.writerows(records)
            return out.getvalue().encode()
        with self.assertRaisesRegex(ValueError,"duplicate"):
            parse(raw(rows+[rows[0]]))
        for column,value in (("Body Mass (g)","0"),("Body Mass (g)","1.5"),("Body Mass (g)",""),
                             ("Sex","unknown"),("Sample Number","-1")):
            with self.subTest(column=column,value=value),self.assertRaises(ValueError):
                parse(raw([{**rows[0],column:value},*rows[1:]]))

    def test_missing_data_excludes_row_without_imputation(self):
        sys.path.insert(0,str(ROOT/"scripts"))
        from analyze_palmer_penguin_mass import parse,group
        rows=list(csv.DictReader((DATA/"penguins_raw.csv").read_text().splitlines()))
        before=group(parse((DATA/"penguins_raw.csv").read_bytes()))
        rows[0]["Body Mass (g)"]="NA"
        out=io.StringIO();w=csv.DictWriter(out,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
        after=group(parse(out.getvalue().encode()))
        self.assertEqual(after[0]["excluded_rows"],before[0]["excluded_rows"]+1)
        self.assertEqual(after[0]["male"]["n"],before[0]["male"]["n"]-1)
        self.assertEqual(after[0]["male"]["sum_g"],before[0]["male"]["sum_g"]-3750)

    def test_registered_claim_and_pinned_provenance(self):
        from hashlib import sha256
        dossier=json.loads(subprocess.check_output([sys.executable,"-B",str(ROOT/"scripts/export_claim_evidence.py"),
                              "export","palmer-penguin-sample-body-mass"]))
        self.assertEqual(dossier["discovery"]["assessment"]["author_claim"],"library_derived")
        self.assertEqual(dossier["discovery"]["assessment"]["independent_reproduction"],"not_performed")
        self.assertEqual(dossier["canonical_records_for_claim"],[])
        self.assertFalse(dossier["canonical_promotion_authorized"])
        report=next(e for e in dossier["connected_entities"] if e["id"]=="artifact-palmer-penguins-report")
        source=next(e for e in dossier["connected_entities"] if e["id"]=="artifact-palmer-penguins-pinned")
        self.assertEqual(report["sha256"],sha256((DATA/"result.json").read_bytes()).hexdigest())
        for name,pin in source["source_sha256"].items():
            self.assertEqual(sha256((DATA/name).read_bytes()).hexdigest(),pin)
        self.assertEqual(source["license"],"CC0")

    def test_modified_source_rejected_even_when_csv_valid(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/"source.csv"
            path.write_bytes((DATA/"penguins_raw.csv").read_bytes()+b"\n")
            result=subprocess.run([sys.executable,"-B",str(SCRIPT),"--source",str(path)],capture_output=True)
            self.assertNotEqual(result.returncode,0)
            self.assertEqual(result.stdout,b"")

if __name__=="__main__":
    unittest.main()
