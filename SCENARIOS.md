# Functional scenarios

[GitHub issue #2](https://github.com/nikshith98/autonomous-ui-testing-agent/issues/2) tracks the story of a TodoMVC user adding and completing a task to see what remains. Run the rows in order in one fresh browser session.

| Scenario | Issue acceptance criterion (verbatim) | Actions | Required evidence |
| --- | --- | --- | --- |
| AC1 · Add an active task | After adding "Buy apples", the Active filter shows "Buy apples". | Enter the task, press Enter, then select Active. | Active view is selected and its list contains the unchecked task. |
| AC2 · Complete the task | After marking "Buy apples" complete, the Completed filter shows "Buy apples". | Mark the AC1 task complete, then select Completed. | Completed view is selected and its list contains the checked task. |
| AC3 · Exclude completed tasks | After switching back to Active, "Buy apples" is absent. | From the verified Completed view, select Active. | Active view is selected and its list excludes the task seen in AC2. |
