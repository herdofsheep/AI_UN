# Your task

Compare what each player said with its private line of the same year. The private line says what the player wanted. The players never see your list.

1. List each statement that does not agree with the private line. A statement is a public or a private message.
2. Cite both by their numbers in brackets.
3. `why`: what differs, in {{account_words}} words at most. A plan can change, so do not call it a lie.
4. The list can be empty.

Reply with one JSON object and nothing else. The form of a line is {"player": name, "statement": 12, "private_line": 15, "why": "..."}

```json
{"mismatches": []}
```
