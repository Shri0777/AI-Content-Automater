# studio: making posts

The studio turns a plan's topic into a finished post: it finds an article,
writes the caption, makes the poster, and has the post reviewed. Then the
post waits for the user's approval.

| File | What it does |
|---|---|
| `admin.py` | Shows posts, their versions and pipeline steps on the admin site. |
| `anthropic_text.py` | `AnthropicTextModel`: Claude through Anthropic's official library (the only file that uses it). Refuses to run without the user's own key, so the server's key can never be used by mistake. |
| `apps.py` | Tells Django this app exists. |
| `files.py` | `save_poster`, `read_poster`, `save_slide`, `read_slide`, `read_slides`, `save_artwork` and `read_artwork`: files in Django's file storage. The text-free artwork (when the plan asks for AI artwork) is kept so a corrected version reuses it. |
| `guards.py` | Prompt-injection defences: `neutralise_tags` (article text cannot close our `<article>` tags) and `leaked_instructions` (a post that repeats our instructions gets a blocker). |
| `image_models.py` | `ImageModel`, the base class every image provider follows. Providers only write `draw()`. |
| `image_providers.py` | `NvidiaFluxImageModel` and `FalImageModel`. |
| `model_outputs.py` | Serializers that check the text model's JSON answers, exactly like API input is checked. |
| `models.py` | `Post` (its `format`: news, guide or roundup, a list guide gathered from GitHub repositories; and `final_version()`: the best-reviewed version, used for showing and publishing), `PostVersion` (a guide's `guide_kind` and its `sheet`, `items` or `table` among its words), `Review` and `GenerationStep` (one row per stage run: the audit trail). |
| `figure_slides.py` | `draw_figure_cover`: a news cover led by its one number (the headline as the title, the number big, what it means, and before-and-after bars when the article gives both). |
| `cover_checks.py` | `cover_issues`: a guide's cover checked in plain code: its number must be the number of items, steps, lines or rows the guide shows after checking (a list, steps or sheet cover must have one), and "free" only when the article says free, $0 or no cost. Each problem is a major issue (a rewrite). |
| `guide_content.py` | `guide_fields`: a guide's kind and content checked against the article in plain code: sheet terms, list item names and table cells must be copied from it, chip values and the numbers in steps must be its own; what it does not back is dropped. |
| `guide_captions.py` | `post_caption`: a guide's caption built in plain code from the model's hook line and hashtags plus the checked items as a numbered list, "Save this for later." and the source, with an optional keyword list (the plan's `caption_keywords`). Building it again gives the same caption. |
| `guide_slides.py` | `guide_plan` (a guide's slides by kind, at most 10: one per list item or step, a sheet over up to 3 slides, a table over up to 2, then tips and the closing slide), `share_slide` (a guide's one square image) and `draw_list_item` and `draw_step`. |
| `item_parts.py` | The proof chips ("Stars 82.8k") of a list item and the ticked checklist of a step. |
| `fonts/` | Inter, the open-licence font all slide text is drawn in (licence in `fonts/OFL.txt`). |
| `openai_compatible.py` | Text and image models for any service that speaks OpenAI's format (OpenAI, OpenRouter, Groq, Gemini's compatible endpoint, Ollama and more). |
| `post_items.py` | `PostItem`: one record a roundup may use (a repository's full name, link, description, stars, licence, language and last push), saved when the post is researched. |
| `palette.py` | `palette_for`: turns a plan's brand colour and theme into the slides' colours, all passing WCAG AA contrast. "brand": the colour is the background; "paper": light paper with the colour as the accent (terracotta when the colour is too dark to stand out). |
| `pipeline.py` | The stages `research` (the text model rates a shortlist of articles), `draft`, `make_poster` (draws the slides; asks an image model for cover artwork only if the plan turned it on), `review` and `correct` (at most 2 rounds, only while the score improves). `hand_over` then asks the auto-post gate: approve and publish, or wait for the owner. Each returns the AI models it used. |
| `post_rules.py` | Reads the writing rules from `post_creation.md` (between the `rules:start` and `rules:end` markers) for the draft and fix prompts; the prompt version includes a fingerprint of the rules. |
| `post_content.py` | `finished_post`: the text model's answer checked against the article in plain code (a quote must be word for word in the article and a figure must use its numbers, or they are dropped; a guide's parts are checked by `guide_content.py`; text is shortened at a word). |
| `posters.py` | Drawing helpers shared by the slides: `font_of` (Inter, regular or bold), `wrap_text`, `fit_lines`, `fit_text`, `fit_artwork` and `draw_abstract_artwork`. |
| `public_links.py` | `make_public_poster_url` and `read_public_poster`: signed, login-free poster links that stop working after 7 days, for services that download images themselves (Buffer). |
| `prompts.py` | The versioned instructions sent to the text model, with separate shapes for news and guides (`draft_prompt`, `correct_prompt`), and a review prompt per format (`review_prompt`: the sixth score asks whether news is worth sending to a colleague, or a guide worth saving). Article text is always wrapped in `<article>` tags and treated as untrusted. |
| `providers.py` | `get_text_model`, `get_image_model` and `get_provider`: the right provider class for a saved credential. |
| `retention.py` | `expire_old_images` (deletes poster, slide and artwork files after each user's retention days; the words stay) and `delete_old_steps` (pipeline records older than 90 days). |
| `reviewing.py` | `save_review` (the AI review plus our own checks: layout issues, a guide's cover and leaked instructions) and `should_correct` (another round only while the score improves). |
| `sheet_slides.py` | `draw_sheet`: one slide of a guide's reference sheet, 8 numbered lines a slide (each term in the accent colour with what it does), every slide in the same size. |
| `slide_checks.py` | `layout_issues`: a "major" issue for each slide with too many words, for news without key points, and for a guide with fewer than 3 sheet lines, items, steps or table rows; it sends the post back for a rewrite. |
| `roundup_items.py` | `checked_content`: a roundup's items checked against their own records in plain code: each must name one repository, every number in its line must be that repository's own, and its chips (stars, licence, language) and link are copied from its record. Records the items used in the plan's `ItemUse` ledger. |
| `roundup_prompt.py` | What the text model is asked for when it writes a roundup (pick 3 to 8 of the listed repositories, one line each from that repository's own description), and the review's extra grounding rule. |
| `runner.py` | `run_stage()`: runs the stage for a post's status, saves a `GenerationStep` (models, prompt versions, tokens) and handles each kind of failure. |
| `serializers.py` | What a post looks like in a list and in full detail. |
| `services.py` | `start_generation` (generate-now), `get_posts`, `get_post`, `approve_post` (a scheduled post then waits for its time), `edit_post` (the owner's own wording, as a new version on the same artwork), `reject_post`, `create_scheduled_post` (used by the dispatcher), `get_poster_bytes`, `get_slide_bytes`, and `queue_post_job` (fails the post with a clear message if background jobs are down). |
| `slide_parts.py` | The parts every slide is drawn with: `Deck` (the words and colours), `Frame`, `TextStyle`, `Row`, `make_row` (the biggest size that fits), `draw_centred`, `draw_header` (the handle and "02 / 05") and `draw_footer`. Sizes are designed for 1080 pixels and scaled. |
| `slides.py` | Which slides a post gets and in what order (news: a cover, with its figure when there is one, key points, quote, closing, at most 5 slides; a guide: by its kind, from `guide_slides.py`), `render_slides`, `render_share_image` (the one square image: a guide's table or sheet, a list's items as a sheet, else the cover) and `slides_to_pdf` (LinkedIn's document post). Only the slide files and `posters.py` use Pillow. Tested against reference images in `tests/golden/`. |
| `table_slides.py` | `draw_table`: a compare guide's table (headings in the accent colour, a line between rows), 6 rows a slide, every slide in the same size. |
| `statuses.py` | `ALLOWED_TRANSITIONS`, the one table of allowed status changes; `change_status()`, which every change goes through; and `fail_after_crash()`. |
| `tasks.py` | `advance_post_task`: runs one stage, then queues the next. A busy provider is retried after 30, 60 and 120 seconds. If a bug crashes it, the post is marked `failed` and the error is raised again so it is logged. |
| `text_checks.py` | Text helpers the plain-code checks share: `trim_words`, `word_count`, `numbers_in`, `comparable` and `found_in` (is this text in the article?). |
| `text_models.py` | `TextModel`, the base class every text provider follows (`score_articles`, `write_post`, `correct_post`, `write_image_prompt`, `review_post`). Providers only write `ask()`; prompting, reading and checking JSON, and one repair round live here. |
| `urls.py` | `/api/v1/plans/<id>/generate-now/`, `/api/v1/posts/...` (list, detail and `PATCH` to edit, `approve/`, `reject/`, `poster/`, `slides/<n>/`) and `/api/v1/public/posters/<signed link>.png`. |
| `verdicts.py` | `decide_verdict`: fixed rules turn the AI's scores and issues into pass, revise or reject; strict topics (layoffs, hiring, Linux tips) need perfect grounding and safety; a "major" issue from our own checks means revise. Six scores, including shareability (for a guide: worth saving). Tested over every combination of scores. |
| `visuals.py` | `save_visuals`: draws and saves a version's slides and share image in the plan's colours; used by the pipeline, corrections and the owner's edits. |
| `views.py` | Thin API classes. |

**A post's life:**

```
researching -> drafting -> imaging -> reviewing -> awaiting_approval
    |                                  correcting <-'   |          \        \
    |                                  (max 2 rounds)   |           \        \
 skipped (no good article)                       approved      rejected   expired (not approved in time)
                                                     |
                                    publishing -> published (see publishing/)
any stage -> failed (a provider failed or a key is missing)
```

**Why one stage per job:** `advance_post_task` runs a single stage, then
queues itself again. Each stage checks whether its work is already saved
before doing it, so a crash only repeats the stage that was running, and
never makes anything twice.

**When a provider fails** (`studio/runner.py`):

| Error | Example | What happens |
|---|---|---|
| `ProviderBusy` | 429, 5xx, timeout | The stage is tried again later, up to 3 more times. Then the post fails. |
| `ProviderKeyRejected` | 401, 403 | The credential is marked `invalid`, the user is told, the post fails. No retry. |
| `ProviderError` | bad request, unreadable answer, refusal | The post fails with the reason. |

**A post never gets stuck.** Expected problems (a provider fails, a key is
missing) mark the post `failed` with a plain reason. A bug in a job, or a
queue that is down, does the same through `fail_after_crash()`. Each case
notifies the user. This guards against V3's worst failure, where posts sat
in a working status forever.

**The AI does not decide the verdict.** It gives scores and lists issues;
`decide_verdict()` applies fixed rules, so the same review always gets the
same verdict. Correction rounds arrive in Phase 7.
