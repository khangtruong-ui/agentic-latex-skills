# Reader Persona Profiles & Output Templates

Use these profiles to calibrate question depth, vocabulary, and expectations to the reader and PDF type.

---

## 1. Built-In Persona Profiles

| Persona ID | Baseline Knowledge (Knows Well) | Knowledge Gap (Needs Explained) | Signature Question Style |
| :--- | :--- | :--- | :--- |
| **`smart-newcomer`** ("The New Guy") | General Python, ML, probability, linear algebra, reading plots & code | Domain-specific physics/chemistry/forensics primitives, jargon, specialized metrics, dataset lore | *"Wait---before Eq. 2, what physically causes X? Why is a score of 0.53 good here instead of random?"* |
| **`onboarding-teammate`** | Software engineering, PyTorch, git/PRs, data pipelines | Exact repo conventions, artifact aliases, caching traps, why legacy scripts or splits failed | *"If I run this pipeline tomorrow on a fresh box, which checkpoint/column alias actually triggers fallback branch B?"* |
| **`adjacent-researcher`** | Research methodology, optimization, attention/contrastive losses, statistical tests | Niche venue conventions, domain-specific failure modes, exact prior baselines | *"How does this differ conceptually from standard ensembling? Could the gain come from resolution rather than routing?"* |
| **`domain-specialist`** | Deep domain physics, classic & SOTA benchmarks, known dataset flaws | Only the author's specific design choices and hidden assumptions | *"Why did you exclude subset X instead of re-splitting it? How do we know metric Y isn't inflated by near-duplicates?"* |
| **`external-stakeholder`** | High-level product/ML literacy, risk/ROI, deployment trade-offs | Low-level equations, proprietary internals, niche academic acronyms | *"What guarantees do I get on unseen data? What happens when this fails, and which claims are verified vs.\ pending?"* |

### Composing a Custom Persona
When the user specifies a custom reader (e.g., *"undergrad CS senior reading a proteomics paper"* or *"VP of Engineering reviewing a security brief"*), explicitly declare:
1. **Knows well:** 3--4 core competencies.
2. **Does NOT know:** 3--4 blind spots.
3. **Goal while reading:** What decision or understanding they need by the last page.

---

## 2. Document-Type Applicability Matrix

| PDF Type | Primary Recommended Persona(s) | Secondary Persona(s) | Avoid |
| :--- | :--- | :--- | :--- |
| **Technical Report** (onboarding manual) | `smart-newcomer`, `onboarding-teammate` | `domain-specialist` | Treating it like a 4-page executive brief |
| **Academic / Summary Paper** | `adjacent-researcher`, `domain-specialist` | `smart-newcomer` | Demanding raw CLI/Parquet dumps |
| **Minimized / IP-Safe Brief** | `external-stakeholder` | `adjacent-researcher` | Demanding redacted backbones, code URLs, or hyperparameters |
| **External Paper / Spec / Slides** | `smart-newcomer`, `adjacent-researcher` | `onboarding-teammate`, `domain-specialist` | Guessing undocumented internal context |

---

## 3. Diagnostic Question Bank Output Template

```markdown
# Persona Q&A Audit: <Document Title>

**Persona:** `<persona-id>` (<1-line calibration: knows X, lacks Y, goal Z>)
**PDF Type:** <type> | **Pages:** <N> | **Top Dense Pages:** p. A, p. B, p. C

## 1. Jargon & Onboarding Snapshot
- **Unexpanded Acronyms Caught:** <list with first-use pages>
- **Abrupt Technical Identifiers:** <list with first-use pages>
- **Highest-Friction Pages:** p. X (why), p. Y (why)

## 2. Questions by Category

### A. Intuition & First Principles
- **[Q1]** *(p. X, Sec. Y)* "<In-character question?>"
  - **Why this persona asks:** <knowledge gap or confusion trigger>
  - **Strong answer / PDF fix:** <concrete 1--2 sentence explanation, worked example, or edit>

### B. Equations, Symbols & Edge Cases
- **[Q2]** ...

### C. Data, Validation & Trustworthiness
- **[Q3]** ...

### D. Practical / Scope & Next Steps
- **[Q4]** ...

## 3. Comprehension Friction Scorecard (1 = Smooth, 5 = Blocked)
| Dimension | Score | Evidence (Page / Term) |
| :--- | :---: | :--- |
| Domain onboarding & intuition | X / 5 | ... |
| Acronym & symbol self-containment | X / 5 | ... |
| Formula & worked-example clarity | X / 5 | ... |
| Visual/diagram readability | X / 5 | ... |
| Claim scope & caveat transparency | X / 5 | ... |

## 4. Top 3 High-Leverage Clarity Fixes
1. ...
2. ...
3. ...
```

---

## 4. Interactive Socratic Mode Guidelines

- Open with a 2-line persona introduction and ask **2--3 crisp, connected questions** anchored to the opening/core section.
- Wait for the user's answer before moving deeper.
- Acknowledge accurate explanations briefly, push back politely where jargon crept in or an assumption went unstated, and follow up with progressively harder questions targeting dense interior pages.
