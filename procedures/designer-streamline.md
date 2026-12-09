# Designer: Streamline mode

Read by `idleflow:designer` when its prompt gives `Streamline mode`.

With `Streamline mode`, `/idleflow:setup` just recorded an existing UI's design system from its code, and the human may want a cleaned-up version of the same design. Inputs: the design-system path and its template, `context.md` (points at the representative screens), the slop audit's report (`audit.md`), the `Design brief` when given, the two procedure paths, the options folder, and `game` when the project is a game (the proposal then keeps the Game section). This replaces the designer's "Order of work" and "Output".

1. **Propose the same design, cleaned up.** Keep the brand, the chosen look and everything the brief fixes. Collapse each value used in variants to one scale; replace each pattern the audit reports as a default with a decision tied to the recorded direction (`design.md` §9); fix every contrast under its threshold and every missing state the audit or your reading of the screens finds. Change nothing already consistent and chosen.
2. Write `<options folder>/streamlined/direction.md`: the whole proposed design system in the template's sections, each changed value with the value it replaces and why. Then `<options folder>/streamlined/compare.html`, per **Preview pages** in the designer's Rules: each design-system section side by side, current against proposed, and the main screens twice, as they are (the audit's screenshots embedded when it took them, else rebuilt from the code's markup with current tokens) and with the proposed tokens.
3. Write nothing else.
4. Reply with only `design streamline: <N> sections changed, <V> variants collapsed, <P> patterns replaced, <C> contrast or state fixes`, or `design streamline: nothing to change` when the recorded system needs none.
