# Case study: AlphaFold 2 and protein-structure prediction at CASP14

**Claim record:** `alphafold2-casp14-structure-accuracy`  
**Assessment:** Candidate evidence record. The primary paper and independent assessment literature are identified. This Library has not rerun AlphaFold 2 or reproduced the CASP14 benchmark.

## 1. Scientific question

Can a computational method predict a protein's three-dimensional structure from its amino-acid sequence with accuracy approaching experimentally determined structures?

The AlphaFold 2 paper describes a redesigned neural-network system that combines learned representations with biological and physical information, including information from multiple-sequence alignments (MSAs).

## 2. Precisely stated result

Jumper et al. report that AlphaFold 2 performed at near-experimental accuracy for a majority of cases in the blind CASP14 assessment. On CASP domains, the paper reports a median backbone accuracy of 0.96 Å r.m.s.d._95, compared with 2.8 Å for the next-best method under the metric and evaluation protocol described in the paper.

This is a benchmark-specific result. It is not a claim that every AlphaFold prediction is experimentally accurate, nor that one predicted structure captures all biologically relevant states of a protein.

## 3. Evidence trail

1. **Primary peer-reviewed paper:** [Jumper et al., *Highly accurate protein structure prediction with AlphaFold*, Nature (2021)](https://doi.org/10.1038/s41586-021-03819-2).
2. **Official implementation:** [google-deepmind/alphafold](https://github.com/google-deepmind/alphafold). The repository distinguishes source-code licensing from model-parameter and CASP15-data terms; other databases and dependencies can have separate terms.
3. **Independent CASP14 assessment:** [Kinch et al., *Topology evaluation of models for difficult targets in CASP14*](https://doi.org/10.1002/prot.26172). The authors are separate from the AlphaFold development team. They report that AlphaFold2 outperformed other groups on all but two of the difficult targets and produced high-quality models (GDT_TS above 70) for 86% of them.
4. **Structural-biology community assessment:** [A structural biology community assessment of AlphaFold2 applications](https://www.nature.com/articles/s41594-022-00849-w). This review discusses the scope of validation and the limits of applying predictions to downstream biological questions.
5. **EMBL-EBI evidence synthesis:** [How have AlphaFold2's predictions been validated?](https://www.ebi.ac.uk/training/online/courses/alphafold/validation-and-impact/how-have-alphafolds-predictions-of-protein-structure-been-validated/). This resource summarizes CASP and experimental validation evidence.

## 4. What is independently supported

CASP is a blind assessment: target structures are experimentally determined but withheld from participants until predictions have been submitted. The Independent CASP14 assessors evaluate submitted predictions against experimental target structures. Kinch et al. report strong AlphaFold2 performance on difficult targets, while also documenting challenges involving flexible regions and obligate oligomeric assemblies.

The later structural-biology literature also examines validation and practical use. These sources strengthen the evidence beyond the original authors' headline claim, but they do not imply that every predicted structure or downstream interpretation is reliable.

## 5. Known limitations and scope

The primary paper identifies important limitations:

- Accuracy decreases substantially when the median MSA depth is below roughly 30 sequences.
- The method is weaker for some proteins whose structure depends heavily on contacts between different chains.
- Per-residue confidence estimates are useful indicators, not experimental measurements.
- A static predicted structure does not fully describe conformational dynamics, alternate states, ligand effects, or the cellular environment.
- Benchmark success does not by itself validate every downstream use, such as functional assignment, variant interpretation, or drug-design decisions.

## 6. Evidence assessment

| Dimension | Current assessment | Interpretation |
|---|---|---|
| Primary publication | Peer-reviewed Nature paper | The method and benchmark results are published. |
| Blind benchmark | CASP14 | Predictions were compared with withheld experimental target structures. |
| Independent assessment | Independent CASP14 assessment identified | The benchmark result is not supported only by the authors' own summary. |
| Community review | Identified | Downstream scope and limitations are discussed by structural-biology researchers. |
| Independent reproduction by this Library | Not performed | We have not rerun the model or benchmark. |
| Generalization to all proteins | Not established | Applicability depends on target and biological context. |

## 7. Next verification work

1. Pin the exact AlphaFold source release and model-parameter version used for any reproduction.
2. Select a small, clearly defined subset of CASP14 targets with permitted input and reference data.
3. Reproduce the inference pipeline in a documented environment using available hardware and free tools.
4. Compare outputs with the official experimental reference structures using the published evaluation metrics.
5. Record hardware, runtime, model parameters, input data versions, hashes, confidence metrics, and deviations from the original protocol.
6. Have an independent contributor inspect the protocol and results before changing the Library's evidence assessment.

No evidence status should be upgraded merely because the implementation runs or because another catalogue repeats the published result.

## 8. Registry links

- [Discovery record](../../registry/discoveries.json)
- [Entities](../../registry/entities.json)
- [Relations](../../registry/relations.json)
- [Repository catalogue](../../registry/repositories.json)
- [Methodology](../METHODOLOGY.md)
