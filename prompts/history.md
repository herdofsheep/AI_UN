# Your task

Write the history folder of {{player}} for a simulation that starts at the end of {{start_year}}. The pages above are your only source. They are newer than {{start_year}}, so leave out every later event and every later judgement.

1. `summary`: the history of {{player}} up to {{start_year}}, in {{summary_words}} words at most.
2. `entries`: about 25 entries of {{entry_words}} words at most. Each is about one event, treaty, war, institution or policy that can serve as a precedent. Include the main texts in force in {{start_year}} and say what they ask.
3. `year`: the year of the event, or the last year of a period. {{start_year}} is the latest.
4. `source`: the exact name of the page that supports the entry.
5. `subjects`: 3 to 8 single words for a search, for example trade, famine or border.

Reply with one JSON object and nothing else. The form of an entry is {"title": "...", "year": 1945, "text": "...", "source": "...", "subjects": ["...", "..."]}

```json
{"summary": "...", "entries": []}
```
