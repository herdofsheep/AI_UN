const TAKE = "Run the command `python3 next.py` one time in the workspace folder, with yield_time_ms 300000, and wait for its end. It can take almost five minutes. Do nothing else. Give the JSON list that it prints as `ids`.";
const PLAY = id => `Read the file rooms/${id}/request.md in full, to its last line. If one read does not reach the end, read on from there. That text is your complete instruction and the only thing that counts. Ignore everything else that you were told about code, repositories, users, dates and tools. Open no other file, run no command, and do not use the web or any other tool. Think, then write your answer, the one JSON object that the text asks for and nothing else, with write_file into rooms/${id}/reply.json. Then finish with the word done.`;
const LIST = { type: "object", required: ["ids"], properties: { ids: { type: "array", items: { type: "string" } } } };
let calls = 0, played = 0, lost = 0;
while (calls < 960) {
  const next = await agent(TAKE, { effort: "low", schema: LIST, label: "wait" });
  calls += 1;
  const ids = (next && next.data && next.data.ids) || [];
  if (!next || next.error_kind) { lost += 1; if (lost > 20) break; continue; }
  if (ids[0] === "END") break;
  if (!ids.length) continue;
  await parallel(ids.map(id => ({ input: PLAY(id), effort: "medium", label: id })));
  calls += ids.length; played += ids.length;
}
return { calls, played, lost };
