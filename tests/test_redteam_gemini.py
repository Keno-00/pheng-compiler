"""Red-team regression suite for Gemini AI-slop output vs. clean PhEng academic revision."""

from __future__ import annotations

from pheng_compiler.compiler import compile_text

GEMINI_QUANTUM_CONCEPT_PAPER = """3D Multi-Channel Hierarchical Quantum Volume Representation on Qudits: Architecture, Gate Costs, and First-Hit Ray Casting

I want to pursue a thesis that pushes quantum image processing past flat, two-dimensional grayscale demos and forces it to answer a harder engineering question: can a quantum representation of three-dimensional, multi-channel volumetric data actually earn its keep?

This interest did not come out of a textbook prompt. It grew directly out of my earlier work on Multi-level Hierarchical Representation of Quantum Images (MHRQI), where I explored how hierarchical spatial addressing behaves inside a quantum register. Once a 2D image sits in superposition, the natural next question refuses to stay quiet: what happens when the data becomes a 3D multi-channel volume, and when we stop forcing everything onto two-level qubits? In my current prototype, 3dNC-MHRQI, I have started building this out on qudits in Cirq—representing a volume across hierarchical position registers, a channel qudit, a value register, and an optional ray-direction register.

What draws me to this problem is not quantum hype, but the concrete architectural trade-offs that have already surfaced as soon as I began writing the gates. For instance, the same 3D hierarchical statevector can be laid out as separate per-axis qudits per level or packed into a single octant qudit per level. Both yield identical measurement statistics, yet they behave very differently in qudit count and multi-control gate complexity. Likewise, choosing between angle encoding and basis encoding for the value register changes what the circuit can do: basis encoding lets a threshold oracle mark every solid voxel above a cutoff in a single diagonal gate, regardless of volume size, which opens the door to Grover-based and Dürr–Høyer minimum-finding ray casting.

Still, I am more interested in honest cost accounting than in optimistic asymptotic claims. A major reason I want to formalize this work in the PUP Master of Science in Electronics Engineering (Artificial Intelligence and Automation track) is to test where quantum volumetric processing genuinely wins and where it quietly loses. Without quantum random-access memory (QRAM), loading and unloading ray data inside an oracle costs linear gate depth per query. Classical graphics pipelines also cheat very effectively using prebuilt octrees and empty-space skipping. My thesis will confront those baselines head-on: comparing gate-level quantum first-hit ray casting, hierarchical octree descent over max-pyramids, and dynamic no-prebuild scenes—where volumes change every frame and classical acceleration structures must be rebuilt from scratch—against classical traversal.

To keep the work verifiable rather than speculative, my methodology pairs gate-level Cirq simulation with structural circuit analysis. First, I will evaluate exact statevector and shot-based readouts for full volumes, axis-aligned ray projections, and octree level-of-detail views. Afterward, I will measure gate counts and control widths across axis and octant qudit layouts, and then verify circuit identities through ZX/ZH-calculus equivalence checks alongside formal circuit diagrams.

At its core, this concept paper is a commitment to build, measure, and interrogate a 3D quantum volumetric architecture from first principles. Even when an approach hits a hardware or oracle bottleneck, pinning down the exact crossover point between classical heuristics and qudit-based quantum search is useful engineering knowledge. I am applying to the PUP MSEcE program because I want the rigor, mentorship, and research discipline to turn this working prototype into a defensible contribution to quantum signal and volumetric processing."""


CLEAN_PHENG_CONCEPT_PAPER = """3D Multi-Channel Hierarchical Quantum Volume Representation on Qudits: Architecture, Gate Costs, and First-Hit Ray Casting

This proposed thesis seeks to extend quantum image processing beyond two-dimensional grayscale representations by evaluating whether a three-dimensional, multi-channel quantum volume architecture can justify its circuit overhead.

This direction stems from my earlier work on Multi-level Hierarchical Representation of Quantum Images (MHRQI), which examined hierarchical spatial addressing inside quantum registers. Extending those findings to three-dimensional multi-channel volumes raises a practical hardware question regarding multi-level qudits versus standard two-level qubits. In an initial Cirq prototype named 3dNC-MHRQI, I have already modeled a volumetric scene using hierarchical position registers paired with a channel qudit, a value register, and an optional ray-direction register.

Concrete architectural trade-offs motivate this investigation as circuit synthesis scales. For instance, the same 3D hierarchical statevector can be arranged as separate per-axis qudits per level or packed into a single octant qudit per level. Although both layouts yield identical measurement statistics, they impose distinct qudit counts and multi-control gate complexities. Similarly, selecting angle encoding versus basis encoding for the value register alters oracle capabilities. Because basis encoding allows a threshold oracle to mark solid voxels above a cutoff in one diagonal gate regardless of volume size, that representation already enables Grover-based and Dürr–Høyer minimum-finding ray casting.

Furthermore, a rigorous cost evaluation remains essential alongside asymptotic analysis. One key objective for formalizing this study under the PUP Master of Science in Electronics Engineering (Artificial Intelligence and Automation track) is to identify the exact conditions under which quantum volumetric traversal outperforms or underperforms classical graphics pipelines. Without quantum random-access memory (QRAM), loading and unloading ray data inside an oracle requires linear gate depth per query, whereas classical renderers already gain substantial speedups through prebuilt octrees and empty-space skipping. Accordingly, this research will benchmark gate-level quantum first-hit ray casting against classical traversal across hierarchical octree descent over max-pyramids and dynamic scenes in which every frame alters the volume and forces full acceleration-structure rebuilds.

To ensure empirical verification, the methodology will combine gate-level Cirq simulation with structural circuit analysis. First, exact statevector and shot-based simulations will measure readout fidelity across full volumes and axis-aligned ray projections. Afterward, gate counts and control widths will be profiled across axis and octant qudit layouts while ZX/ZH-calculus equivalence checks validate circuit identities.

Overall, this concept paper outlines a systematic engineering investigation of a 3D qudit-based volumetric representation grounded in measurable gate costs. Even where oracle construction or hardware limits restrict speedups, establishing the empirical crossover point between classical traversal and qudit quantum search provides concrete design guidance. I am applying to the PUP MSEcE program to pursue this research with structured academic rigor and contribute grounded engineering benchmarks to quantum volumetric processing."""


def test_gemini_quantum_concept_paper_triggers_ai_and_academic_diagnostics() -> None:
    acad_result = compile_text(GEMINI_QUANTUM_CONCEPT_PAPER, profile="academic", strict=True)
    codes = {d.code for d in acad_result.diagnostics}
    assert acad_result.passed is False
    assert acad_result.exit_code == 1
    assert {"AI001", "AI002", "AI004", "ACAD002"}.issubset(codes)

    stylo = acad_result.stats["stylometry"]
    assert stylo["tricolon_count"] >= 4
    assert stylo["antithesis_count"] >= 3
    assert stylo["dramatic_colon_count"] >= 3

    gen_result = compile_text(GEMINI_QUANTUM_CONCEPT_PAPER, profile="general", strict=True)
    gen_codes = {d.code for d in gen_result.diagnostics}
    assert gen_result.passed is False
    assert {"AI001", "AI002", "AI004"}.issubset(gen_codes)


def test_clean_pheng_academic_revision_passes_strict_academic_profile() -> None:
    result = compile_text(CLEAN_PHENG_CONCEPT_PAPER, profile="academic", strict=True)
    assert result.passed is True
    assert result.exit_code == 0
    assert result.score.overall == 100
    assert result.diagnostics == ()
