# Literate BetterC Test Case

This is a literate programming test in D BetterC mode.
All prose and other blocks like the JSON metadata block below should be ignored by the compiler.

```json
{
  "name": "literate_test",
  "ignored": true
}
```

Now, let's write our actual D/BetterC code blocks.

```betterc
import core.stdc.stdio;

int main() {
    printf("Hello from Literate BetterC!\n");
    
    // Test kebab-case identifiers (a recently implemented feature)
    int my-var = 100;
    int result = my-var + 23;
    printf("kebab-case value: %d\n", result);
    return 0;
}
```
