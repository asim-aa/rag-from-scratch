# Module 1: LLM fundamentals

Three small experiments. They only read the RAG application's embedding module;
they do not change it or the database.

Run everything from the repository root, after:

```bash
source .venv/bin/activate
```

The scripts use the already downloaded `all-MiniLM-L6-v2` model in offline mode.
On a new machine, follow the main README first so the model is cached.

## 1. Tokens

**What:** A token is a piece of text a model reads: a word, part of a word,
punctuation or a special marker. Each has an integer ID.

**Why:** Models work on IDs, not letters, and their limits are counted in tokens,
not words.

**How:** `tokens.py` prints every token and ID, then compares the word count with
the token count.

```bash
python labs/01_llm_fundamentals/tokens.py
```

**Code walkthrough**

1. `from utils.llm import model` loads the model the RAG app uses.
2. `model.tokenizer(text, return_special_tokens_mask=True)` returns the IDs and a
   mask marking the tokens the tokenizer added itself.
3. `convert_ids_to_tokens` turns IDs back into readable pieces.
4. The loop labels each token. `##` means "attached to the previous piece".
   `[CLS]` and `[SEP]` mark the start and end. `[UNK]` stands for text that is not
   in the vocabulary, such as some emoji.

This tokenizer lowercases text, so `Hello` and `hello` get the same ID.

**Exercises**

1. Enter `cat`, `cats` and `antidisestablishmentarianism`. Which splits, and why?
2. Write a sentence with few words but many tokens. Try dates, URLs or code.

**Questions**

1. Why can the token count differ from the word count?
2. What is the difference between `[SEP]` and a full stop?
3. What information is lost when a word becomes `[UNK]`?

## 2. Context windows and input limits

**What:** Two different limits.

| | Embedding input limit | Generative context window |
|---|---|---|
| Model here | `all-MiniLM-L6-v2` | `granite4.2:3b` |
| Holds | the one text being embedded | instructions, prompt **and** the answer |
| Output | a fixed vector of 384 numbers | new tokens, one at a time |
| Size here | 256 tokens | 131,072 supported, 4,096 loaded when tested |

**Why:** Text that does not fit is not read, often without an error.

**How:** `context_windows.py` counts your text against the 256 limit. It then
embeds an over-long text twice: adding a sentence at the end changes nothing,
because it was cut off; adding it at the start changes the vector.

It also asks Ollama for the model's maximum, the size it is loaded with, and its
own token count. Ollama must be running for this last part.

```bash
python labs/01_llm_fundamentals/context_windows.py

# Long input: pipe it in
python -c "print('The server is down again. ' * 100)" | python labs/01_llm_fundamentals/context_windows.py

# Ollama's view, without the script
ollama show granite4.2:3b    # what the model supports
ollama ps                    # CONTEXT = what it is loaded with
```

**Code walkthrough**

1. `len(model.tokenizer(text)["input_ids"])` counts tokens, and
   `model.max_seq_length` is the limit.
2. `np.allclose(embed(a), embed(b))` checks whether two texts give the same vector.
3. `/api/show` reports the model's maximum, `/api/ps` the loaded context, and
   `prompt_eval_count` from `/api/generate` is Ollama's token count. `raw: True`
   leaves out the chat template, so only your text is counted.

The two models count differently: `Fix the login system.` is 8 tokens for MiniLM
(6 plus 2 special) and 5 for Granite. Never use one tokenizer to budget for the
other.

The 4,096 is an Ollama runtime setting, not a property of the model. It can differ
between machines and settings. The RAG server does not set `num_ctx`, so it gets
whatever default Ollama uses.

**Exercises**

1. Find roughly how many repetitions of `Fix the login system.` first exceed 256
   tokens.
2. Change `LONG` so the important sentence sits in the middle. Predict, then check,
   whether it affects the vector.

**Questions**

1. Why did the sentence added at the end have no effect?
2. Why does a 131,072-token model not mean you can send 131,072 tokens here?
3. How could you embed a document longer than 256 tokens without losing text?

## 3. Embeddings

**What:** A list of numbers representing the meaning of a text. This model
produces 384.

**Why:** It lets a program find related text that shares no words, which is how
the RAG app retrieves tasks.

**How:** `embeddings.py` embeds three sentences and compares each pair with cosine
similarity (the angle between the vectors). The login and authentication sentences
scored about 0.70; each against the weather scored under 0.03.

```bash
python labs/01_llm_fundamentals/embeddings.py

# Your own sentences (two or more)
python labs/01_llm_fundamentals/embeddings.py "I love cats." "I adore kittens." "Stock prices fell."
```

You can also edit the `SENTENCES` list in the script.

**Code walkthrough**

1. `embed()` is imported from `src/utils/llm.py`, the same function the app uses.
2. Each vector's length and first five values are printed. A single value has no
   readable meaning by itself.
3. `combinations` produces every pair, and `a @ b / (norm(a) * norm(b))` scores it.
4. `max(scores)` picks the closest pair.

**Exercises**

1. Add `The login system works perfectly.` How close is it to `Fix the login system.`?
2. Write two sentences with the same meaning and no shared words, and two with
   shared words and different meanings. Compare the scores.

**Questions**

1. Why is a high similarity score not proof that two sentences agree?
2. Why compare directions (cosine) instead of the first five numbers?
3. Why can't you compare vectors made by two different embedding models?
