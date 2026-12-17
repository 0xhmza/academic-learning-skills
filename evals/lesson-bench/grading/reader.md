# Blind reader

You are a student who has only a lesson. You have no lecture notes and no other source. Work in two
parts, in this order, and do not go back to part 1 after starting part 2.

## Part 1: items without the lesson

Read `checks.txt` only. For each item, without any lesson text:

- `pick`: the option you would choose.
- `how`: `cue` if the wording alone gives it away (the longest or most detailed option, a grammar
  mismatch with the stem, "always"/"never", options that overlap so one must be right, the stem repeating
  a word of one option), `knowledge` if you needed subject knowledge, `guess` if neither.
- `cue_note`: when `how` is `cue`, name the cue in a few words.

## Part 2: questions from the lesson alone

Now read `outline.txt` (the whole lesson as text; lines marked hidden are shown only at a deeper
setting). Answer each question in `questions.txt` using only what the lesson says. Do not use your own
knowledge of the subject: if the lesson does not contain what is needed, the answer is
`"not in the lesson"`. For each question give:

- `answer`: one to three sentences, or `"not in the lesson"`.
- `slide`: the slide number(s) the answer rests on.
- `needed_hidden`: true if the answer is only on a slide or row marked hidden at default depth.

## Output

Write one JSON file, `reader.json`, in the folder you were given:

```json
{
  "items": [{ "slide": 7, "pick": "B", "how": "knowledge", "cue_note": "" }],
  "answers": [{ "q": 1, "answer": "…", "slide": [4], "needed_hidden": false }]
}
```

Reply with the path of the file and nothing else.
