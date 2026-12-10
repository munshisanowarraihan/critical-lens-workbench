# Research basis

## Why critique AI output?

A polished AI explanation or diagram can look convincing while misrepresenting a concept. Critical
Lens trains the habit of checking: students judge material whose correctness they don't know in
advance, and must connect a visible detail to the principle that makes it right or wrong.

| Design choice | Basis |
|---|---|
| Students find and fix planted errors | Explaining and correcting **erroneous examples** improves learning (Adams et al., 2014). |
| Students must explain and repair, not just pick | Generating explanations is **constructive** engagement in the ICAP framework, which predicts more learning than active or passive engagement (Chi & Wylie, 2014). |
| Justifications use Claim–Evidence–Reasoning | **CER** structures scientific explanation and gives a rubric for feedback (McNeill & Krajcik, 2008). |
| ~40 % of items are fully accurate and must be defended | Measures **correct acceptance** as well as error detection, and prevents reflexive rejection. |
| Missed misconceptions return in another format | Tests **transfer**, not recall of one picture. |
| Next items are chosen for the student's level, estimated with a one-parameter item response model | Practice stays at a productive difficulty: hard enough to stretch, easy enough to succeed (Rasch, 1960; Wilson et al., 2019). See `adaptive-practice.md`. |
| Every claim is meant to be supported by the section, and derived or unverified facts are listed for human review | **Scientific accuracy** is the safeguard for AI-generated learning material. |

## Where the errors come from: nine misconception families

Errors aren't invented. Each one plants a misconception that research shows students hold, and
misconceptions fall into a small number of recurring patterns. Every item's `fam` field names its
family and sub-type. Worked examples: `web/how-understanding-goes-wrong.html` (§12.2),
`web/passive-transport-misconceptions.html` (§5.2).

| Family | What goes wrong | Source |
|---|---|---|
| Misreading Scientific Terms | A technical word read in its everyday sense; two neighbouring concepts merged | Rector, Nehm & Pearl (2013) |
| Intuitive Biological Reasoning | Purpose as cause (teleology), one "true" form (essentialism), humans as the model (anthropocentrism) | Coley & Tanner (2012) |
| Misclassifying Processes | A process pictured as a substance; an emergent process as a directed one; dynamic balance as stillness | Chi (2005) |
| Overextending Productive Ideas | A useful rule applied beyond its conditions; "more is more"; typical case taken as definition | Smith, diSessa & Roschelle (1993) |
| Simplified Causal Reasoning | One cause acting in a straight line; balancing effects missed | Perkins & Grotzer (2005) |
| Confusing Levels of Organization | Individual vs population, part vs whole | Wilensky & Resnick (1999) |
| Errors with Chance and Quantity | Ratios as guarantees, small samples, conditioning ignored | Tversky & Kahneman (1974) |
| Misreading Models and Diagrams | Representation conventions misread; arbitrary drawing choices read as data | Ainsworth (2006) |
| Persistent Intuitive Theories | Pre-instruction theories merged with what is taught (e.g. blending inheritance) | Vosniadou & Brewer (1992) |

For a new topic, look for topic-specific reports of the misconception as well. For §5.2 these
were Odom (1995), Meir et al. (2005) and Garvin-Doxas & Klymkowsky (2008). For §12.3 they were
Stewart (1982), Kindfield (1991), Allchin (2000) and Smith & Knight (2012).

## Item quality rules (short form)

1. Exactly one error, and it is conceptual: no typos or arithmetic slips.
2. The error comes from a known misconception.
3. Flawed and accurate items look equally confident. Faulty sentences don't use giveaway words like "always", "never" or "must".
4. Accurate items should tempt a student who holds the misconception to reject them.
5. Every fact is supported by the textbook section, and feedback cites the subsection.
6. Feedback follows CER and ends with a transfer question in a new context.
7. Figures are exact. Errors sit in the text, in the figure, or in both.

The full rules and the schema are in [`../generator/GENERATE.md`](../generator/GENERATE.md).

## References

- Adams, D. M., McLaren, B. M., et al. (2014). Using erroneous examples to improve mathematics learning with a web-based tutoring system. *Computers in Human Behavior, 36*, 401–411. https://doi.org/10.1016/j.chb.2014.03.053
- Ainsworth, S. (2006). DeFT: A conceptual framework for considering learning with multiple representations. *Learning and Instruction, 16*(3), 183–198.
- Allchin, D. (2000). Mending Mendelism. *The American Biology Teacher, 62*(9), 632–639.
- Chi, M. T. H. (2005). Commonsense conceptions of emergent processes: Why some misconceptions are robust. *Journal of the Learning Sciences, 14*(2), 161–199.
- Chi, M. T. H., & Wylie, R. (2014). The ICAP framework: Linking cognitive engagement to active learning outcomes. *Educational Psychologist, 49*(4), 219–243. https://doi.org/10.1080/00461520.2014.965823
- Coley, J. D., & Tanner, K. D. (2012). Common origins of diverse misconceptions: Cognitive principles and the development of biology thinking. *CBE—Life Sciences Education, 11*(3), 209–215.
- Garvin-Doxas, K., & Klymkowsky, M. W. (2008). Understanding randomness and its impact on student learning. *CBE—Life Sciences Education, 7*(2), 227–233.
- Kindfield, A. C. H. (1991). Confusing chromosome number and structure: A common student error. *Journal of Biological Education, 25*(3), 193–200.
- Lord, F. M. (1980). *Applications of item response theory to practical testing problems.* Erlbaum.
- McNeill, K. L., & Krajcik, J. (2008). Scientific explanations: Characterizing and evaluating the effects of teachers' instructional practices on student learning. *Journal of Research in Science Teaching, 45*(1), 53–78. https://doi.org/10.1002/tea.20201
- Meir, E., Perry, J., Stal, D., Maruca, S., & Klopfer, E. (2005). How effective are simulated molecular-level experiments for teaching diffusion and osmosis? *Cell Biology Education, 4*(3), 235–248.
- Odom, A. L. (1995). Secondary and college biology students' misconceptions about diffusion and osmosis. *The American Biology Teacher, 57*(7), 409–415.
- Perkins, D. N., & Grotzer, T. A. (2005). Dimensions of causal understanding: The role of complex causal models in students' understanding of science. *Studies in Science Education, 41*(1), 117–166.
- Rasch, G. (1960). *Probabilistic models for some intelligence and attainment tests.* Danish Institute for Educational Research.
- Rector, M. A., Nehm, R. H., & Pearl, D. (2013). Learning the language of evolution: Lexical ambiguity and word meaning in student explanations. *Research in Science Education, 43*(3), 1107–1133.
- Smith, J. P., diSessa, A. A., & Roschelle, J. (1993). Misconceptions reconceived: A constructivist analysis of knowledge in transition. *Journal of the Learning Sciences, 3*(2), 115–163.
- Smith, M. K., & Knight, J. K. (2012). Using the Genetics Concept Assessment to document persistent conceptual difficulties in undergraduate genetics courses. *Genetics, 191*(1), 21–32.
- Stewart, J. (1982). Difficulties experienced by high school students when learning basic Mendelian genetics. *The American Biology Teacher, 44*(2), 80–89.
- Tversky, A., & Kahneman, D. (1974). Judgment under uncertainty: Heuristics and biases. *Science, 185*(4157), 1124–1131.
- Vosniadou, S., & Brewer, W. F. (1992). Mental models of the earth: A study of conceptual change in childhood. *Cognitive Psychology, 24*(4), 535–585.
- Wilensky, U., & Resnick, M. (1999). Thinking in levels: A dynamic systems approach to making sense of the world. *Journal of Science Education and Technology, 8*(1), 3–19.
- Wilson, R. C., Shenhav, A., Straccia, M., & Cohen, J. D. (2019). The eighty five percent rule for optimal learning. *Nature Communications, 10*, 4646.
