# Messages of {{year}}, round {{round}} of {{message_rounds}}

{{so_far}}

{{library}}Write up to {{messages}} messages, or none. A message goes to all players, or in private to one of {{others}}. It has {{message_words}} words at most. The others read it after this round.

You can also ask the library one question, in {{question_words}} words at most. The library holds {{shelf}} from the years up to {{start_year}}, and the main events of this simulation. It gives you the texts that share the most words with your question, so name a subject: an event, a law, a person or a place. The answer comes after this round. Only you read the question and the answer.

Reply with one JSON object and nothing else. An example of one message: {"to": "all" or the name of one player, "text": "..."}

```json
{"messages": [], "question": ""}
```
