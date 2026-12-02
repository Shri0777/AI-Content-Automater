# How posts are made: worth reading, worth saving

This file decides what every post looks like. The part between the
`rules:start` and `rules:end` markers is read by the app and sent to the AI
each time it writes or fixes a post (`studio/post_rules.py`), so **editing
those rules changes the posts** (after restarting the app). Everything else
here explains why the rules are what they are.

## The problem this fixes

The first posters were a decorative AI picture with one line on top, such as
"Quick tip: List folder sizes with du and sort". Nobody saves that: it has no
information you could not guess from the line itself, the picture says
nothing, and "Quick tip" is filler. A post is worth posting when someone
would **save it or send it to a friend** because it holds something useful.

## What the research says

Researched on 2026-11-17. Most public "data" on social formats comes from
marketing tools selling to creators, so it is marked by how much to trust it.

| Finding | Evidence | Trust |
|---|---|---|
| Instagram's own head named watch time, likes per reach and **sends per reach** as the top ranking signals; sends matter most for reaching people who do not follow you. | Adam Mosseri, January 2025, as reported by [Buffer](https://buffer.com/resources/instagram-algorithms/) and [Sprout Social](https://sproutsocial.com/insights/instagram-algorithm/) | Good (first-hand statement, second-hand report) |
| "Sends outweigh likes by 3–5x" | Repeated by many blogs, no primary source; Instagram publishes no multiplier | Ignore |
| Educational carousels are saved and sent more than single images | Third-party studies (for example Metricool, quoted by [Storrito](https://storrito.com/resources/how-instagram-carousels-beat-reels-for-engagement-in-2026-and-when-to-use-each/)); numbers vary from 1.4x to 9x between sources | Direction is consistent; numbers are not |
| On LinkedIn, document (carousel) posts have the highest average engagement rate of any format, 7.00% | [Socialinsider 2026 LinkedIn benchmarks](https://www.socialinsider.io/blog/linkedin-study/), 1.3 million business posts | Fair (large sample, engagement rate only, not reach) |
| Carousels win on engagement but not on reach | [Vulse 2026 benchmarks](https://vulse.co/blog/linkedin-content-benchmarks-2026-which-post-format-drives-most-engagement) | Fair |
| The first image decides everything: a big, short headline (3–7 words) with a clear promise or a challenged belief, high contrast, one focal point | YouTube: "How to Make Instagram Carousels That ACTUALLY Get Views & Reach" ([video](https://www.youtube.com/watch?v=WWyvLYdVaF0)), transcript read in full | Practitioner advice |
| Every slide or block must make sense on its own ("design each slide like a mini poster"); one idea per block | Same video; also [dev.to carousel guide](https://dev.to/fermainpariz/how-to-create-instagram-carousel-posts-that-get-saved-and-shared-2026-guide-1jjm) | Practitioner advice, consistent across sources |
| Tech posts that do well are concrete: numbered steps, real examples, "what to do" | [dev.to carousel guide](https://dev.to/fermainpariz/how-to-create-instagram-carousel-posts-that-get-saved-and-shared-2026-guide-1jjm), [Kontentino: the save is the new like](https://www.kontentino.com/blog/the-save-is-the-new-like-are-you-creating-for-it/) | Practitioner advice |

Not checked: Instagram itself could not be browsed (it needs a logged-in
browser), so no individual Instagram posts were studied. Nothing above is
specific to tech accounts with numbers attached; no source broke results out
that way.

## Update, 2026-11-22: slides, fewer words, no AI art by default

A second research pass on 2026-11-22 changed the form of a post, not its
substance:

| Finding | Evidence | Trust |
|---|---|---|
| Multi-slide posts beat single images: LinkedIn document posts 21.77% median engagement vs 6.52% for images; Instagram carousels 6.9% vs 4.4% | [Buffer, 45M+ posts, Mar 2026](https://buffer.com/resources/data-best-content-format-social-media/); [Socialinsider, 2.45M LinkedIn posts](https://www.socialinsider.io/blog/linkedin-study/) | Fair (vendor data, engagement not reach) |
| On X a copy-link share weighs 20, a reply 5, a like 0.5; "not interested" -43.2, report -234 | X's published ranking weights, as reported by [PPC Land, Sep 2026](https://ppc.land/x-gives-copy-link-shares-a-feed-weight-of-20-against-0-5-for-likes/) | Good (code, second-hand) |
| Content people suspect is AI-made is rated 48% less trustworthy and 57% less authentic | [Raptive, 3,000 US adults, Aug 2025](https://raptive.com/blog/the-ai-stink-is-real-and-its-costing-brands/) | Fair (commissioned study) |
| Meta labels images it detects as AI-generated ("AI info") | [Meta Transparency Center](https://transparency.meta.com/governance/tracking-impact/labeling-ai-content) | Good (first-hand) |

## Update, 2026-12-01: what an Instagram audit showed

An audit of 168 recent public Instagram posts from 15 accounts that cover
our topics (The Rundown AI, The Hacker News, It's FOSS, Rest of World,
Statista, ByteByteGo, WIRED and others) compared each post's likes with its
own account's median. Likes are a stand-in: saves, sends and reach are only
visible to account owners. Samples are small, so these are leads to test.

| Finding | Evidence |
|---|---|
| Breakout posts name who is affected and carry a number | "AI isn't replacing your job…" 33.6×, "SAP… cutting 10,000 jobs" 2.2×; company disputes and vague items 0.15 to 0.45× |
| Breakout covers ran 8 to 18 words (median 11); only 1 of 11 fit an 8-word cap | 11 breakout covers viewed |
| Carousels and single images have the same median (1.00× v 0.98×); carousels break out more often (26% v 16% reach 2×) | 39 carousels, 88 single images |
| 6 and 7 slide carousels all sat at or below 1.13× | 10 posts |
| A cover led by a chart did well | Statista chart covers 3.8× and 3.9× |
| Large quotes on flat colour carried the top post | Rest of World, 1,043 likes v a typical 31 |
| A dense reference sheet was the best evergreen post | ByteByteGo's 25-protocol grid, its best of 11 posts |

What changed because of it: headlines may run to 12 words and must name who
acted and a number or the people affected; news shows the figure on the
cover; news has at most 5 slides; the quote is the biggest text on its
slide; the app only posts news that is clearly useful, and otherwise makes a
**guide** (below) from an article that will still be worth reading in a
year.

## What a post is now

**A post is a set of slides plus a caption**, in one of two formats. The
app picks the format when it picks the article (`newsroom/ranking.py`).

**News** (something that just happened and changes something for the
reader), at most 5 slides:

1. **Cover**: the topic's name, then the headline, big, in the plan's brand
   colour. When the article has a number that matters, the cover leads with
   it: the headline as the title, the number big, what it means, and a
   before-and-after bar pair when the article gives both numbers.
2. **Key points**: 2 to 4 slides (3 is best, 2 when there is a quote), one
   point each, 15 to 25 words.
3. **Quote** (when the article has a strong one): copied word for word, the
   biggest text on its slide, with the speaker's name and role.
4. **Closing**: why it matters, and the source.

**Guide** (something that stays useful: a how-to, an explainer), made when
the topic is evergreen (such as Linux tips) or when no news is good enough,
at most 10 slides. A guide's length is its content: the reference posts
reviewed in design/reference-posts-plan.md ran from 1 to 19 slides, one
item a slide. The AI picks one of four kinds:

| Kind | For | Slides between the cover and the closing slide |
|---|---|---|
| list | several separate tools, resources or courses | one item a slide: its number, its name, what it is, and up to 3 proof chips the article states ("Stars 82.8k", "Price $0") |
| steps | a process done in order | one step a slide: "STEP 1", what to do, how, and up to 3 ticked checks |
| sheet | many short commands, settings or terms | 8 numbered lines a slide over up to 3 slides, numbering carrying on |
| compare | options side by side (paid and free, X and Y) | a table of 2 to 4 columns, 6 rows a slide over up to 2 slides |

The cover makes a specific promise ("6 git commands that undo your
mistakes"); up to 2 tips follow while there is room; the closing slide says
when to use it, with the source. News slides are read in two seconds;
guide slides are scanned and saved, so a sheet slide may hold 8 lines.

Every slide shows the plan's handle (such as "@yourbrand", if set) at the
top left and its place ("02 / 05") at the top right; the cover says "Swipe"
instead. A guide's closing slide adds "Save this for later": a reference is
worth saving, so this is the one request a post makes, drawn by the app
and never written by the AI. Plans choose a theme: their colour as the
background, or light paper with their colour for accents (from the
reference posts reviewed in design/reference-posts-plan.md).

Slides are 1080x1350 (portrait). AI artwork only when the plan asks for it
(off by default: no image model is called); with artwork, the artwork keeps
the cover and the figure follows it. LinkedIn gets the slides as one
document post (a PDF people swipe through). Platforms that show one picture
(X, Facebook, Buffer) get a square image: a guide's table or sheet (a
list's or steps' names listed as a sheet), else the cover (with its figure,
if any).

Plain code checks what it can, for free (studio/post_content.py,
studio/guide_content.py, studio/slide_checks.py): a quote that is not word
for word in the article is dropped, and so is a figure whose number is not
in the article. In a guide, a sheet term, a list item's name or a table
cell that is not copied from the article is dropped, and so is a chip whose
value is not the article's, or a step with a number the article does not
give. Whether each step is really stated in the article is left to the AI
review. A slide with too many words, or a guide with fewer than 3 sheet
lines, items, steps or table rows, sends the post back for a rewrite. So
does a guide cover whose number is not the number of items the guide shows
after that checking, a list, steps or sheet cover with no number, and a
cover that says "free" when the article does not say free, $0 or no cost
(studio/cover_checks.py). The cover's number may be in figures below 1,000
("7 tools") or in words ("Twenty-five shortcuts", "A dozen tools"); a lone
"one" is not read as a count, since covers use it as a word ("one place").
The AI review also scores **shareability**: for news, would a busy
professional send this to a colleague? For a guide, would someone save it
to use again?

**The caption** of a news post goes deeper: what happened, why it matters
and to whom, what to do about it, then one specific question that invites
replies (sends and replies are what platforms reward), then the source
link. A guide's caption repeats the list, as the reference posts do: the
AI writes one hook line and up to 3 hashtags, and plain code adds the
numbered list (one line an item, from the checked items, so it never lists
something the slides do not show), "Save this for later.", the hashtags and
the source (studio/guide_captions.py). A plan can also end guide captions
with a bracketed keyword list (the topic's name and the items' names) for
Instagram search; it is off by default because its effect is unproven.

**Roundups** gather items from several sources instead of one article, as
the strongest reference lists do. Today the source is GitHub: a plan with
"roundups" on (off by default) can make, where it would make a guide, a
list of the topic's most-starred open-source repositories, taking turns
with article guides (newsroom/roundups.py). Plain code keeps only
repositories worth recommending: maintained in the last year, an open
licence GitHub recognises, at least 200 stars, a description and a main
language (so reading lists of links are left out). The AI picks 3 to 8 and
writes one line each from that repository's own description; it says
"open-source", never "free". Then each item is checked against its own
record (studio/roundup_items.py): it must name one repository, every
number in its line must be that repository's, and its proof chips (stars,
licence, language) and link are copied from the record, never written by
the AI. A roundup is drawn as a list guide, its caption lists every
repository with its link, and a plan never posts the same repository
twice.

**Comment replies** copy the reference posts' "comment a word and I'll
send you the links". A plan can turn them on (off by default) with its own
keyword (LINK unless it picks another). Then, on accounts that can answer a
comment privately (Facebook Pages today), the app adds one line to the
caption, "Comment LINK to get the links in a private message", and each
comment with that word gets one private message: the post's links (a
roundup's repositories) and its source (publishing/comment_replies.py). The
AI never writes this line or the message. Each comment is answered once,
only within 7 days, at most 100 a day per account. It is off by default
because platforms may show posts that ask for comments to fewer people,
and because Meta must review the app before messages reach people outside
it.

<!-- rules:start -->
Write for a curious professional who will only save or share a post that
teaches them something. Every post must pass this test: "Would someone send
this to a colleague or save it for later?"

The post is a set of slides people swipe through, plus a caption. A news
slide is read in about two seconds, so it holds one idea in few words. A
guide's slides are scanned and saved, so they may be denser.
There are two kinds of post: news and guides. Follow the part for the kind
you are asked to write; the headline and takeaway rules apply to both.

Headline (the cover slide), for both kinds:
- At most 12 words and 80 characters, in plain words.
- News: name who acted, plus the number or the people affected. Examples:
  "OpenAI cuts GPT API prices by 50% for every paid tier", "SAP plans to
  cut 10,000 jobs as it shifts to AI".
- Guide: a number, the concrete thing and what the reader gains.
  Examples: "6 git commands that undo your mistakes", "5 free tools that
  replace paid screen recorders". Say "free" only when the article says it
  is free or costs nothing.
- Never start with "Quick tip", "Breaking", "Did you know", "Here's" or an
  emoji. No clickbait, no question you cannot answer.
- Optional subhead: at most 8 words that complete the headline, drawn in a
  softer colour under it ("6 git commands that undo your mistakes" /
  "before anyone else notices"). Leave it empty when the headline says it
  all. It never adds a fact the article does not state.

News: key points (one slide each):
- 2 to 4 points (3 is best, at most 2 when there is a quote), each one
  complete sentence of 15 to 25 words.
- Each point makes sense on its own and is concrete: a figure, a name, a
  date, a deadline, a before-and-after, or a step someone can take.
- Cover, in this order where the article allows: what happened, the key
  detail, why it matters and to whom, what the reader can do.
- Never pad: no "This is a big deal", "Stay tuned", "Exciting times".
- Every point must be stated in or directly follow from the article.

News: figure (shown big on the cover; leave it out when there is none):
- The one number that matters most, written exactly as the article gives it,
  with a short label saying what it means.
- Add a before-and-after comparison only if the article states both numbers.
- Never work out, round or convert a number yourself.

News: quote (its own slide; leave it out when there is none):
- Only a sentence copied word for word from the article, with the speaker's
  name and role as the article gives them. A quote that is not in the
  article is removed.

Guide: choose the kind that suits the article, and fill only that kind:
- list: 3 to 8 tools, resources or courses the article presents, one slide
  each. Each has its name exactly as the article gives it, what it is or
  does in at most 14 words, and up to 3 proof chips the article states,
  such as stars, time, level or price, each value copied from the article.
- steps: 3 to 8 steps in the order the article gives them. Each has what
  to do in at most 8 words, how in at most 30 words, and up to 3 short
  checks. Every step must be one the article describes.
- sheet: 4 to 24 lines, 8 a slide. Each line is a term (a command, an
  option, a setting, a tool or a name) copied exactly as the article writes
  it, and what it does or when to use it in at most 12 words. Order the
  lines the way someone would use them.
- compare: a table of 2 to 4 columns and 3 to 12 rows, such as paid tools
  and their free alternatives. Every cell is a name, a price or a short
  phrase copied word for word from the article; the first cell says what
  the row is.
- Never invent a command, a tool, a price or a step: anything not in the
  article is removed.
- Then up to 2 key points: tips or warnings that do not fit the layout,
  each 15 to 25 words (for example what to check before running a command).

Takeaway (the closing slide):
- One sentence of at most 20 words. News: why it matters, or what to do
  next. Guide: when to use what it shows.

News caption:
- Open with one line that says why this matters to the reader.
- Then short paragraphs: what happened or what the guide teaches (with the
  specifics), why it matters, who is affected, and one practical takeaway
  or next step.
- Keep the article's numbers, names and dates exact. Quote nothing you
  cannot see in the article. Say "the article does not say" rather than
  guess.
- Plain, friendly language. Explain any jargon in a few words.
- Then one specific question that invites readers to share their own
  experience or view, for example "Would a 50% price cut change which model
  your team uses?". Never a generic "What do you think?", and never ask for
  likes, shares or follows.
- At most 3 relevant hashtags, after the question, before the source line.
- End with the line "Source: <source name>, <article link>".

Guide caption:
- Write only one hook line of at most 25 words: the payoff ("Six commands
  that get you out of a broken git state") or a question the guide
  answers. Then up to 3 relevant hashtags.
- The app adds the rest in plain code: the guide's items, steps, lines or
  rows as a numbered list (one line each), "Save this for later.", the
  hashtags and the source. Never write the list or the source yourself.
- The same rules for words apply: exact numbers and names, plain language,
  no requests for likes, shares or follows.

If the article is thin (no real facts beyond the title), write fewer points,
items or lines rather than inventing any, and leave out the figure and the
quote.
<!-- rules:end -->

## Topics

A plan follows one or more topics. Each built-in topic reads a handful of
news feeds that were checked to answer (the list, with the feeds, is in
`newsroom/topics.json`). An article is only used for news when the AI rates
it clearly useful to readers (4 of 5 or more), not just relevant and true.
When nothing qualifies, the plan makes a guide from an article it rates
lasting and useful, unless the plan's "make a guide instead" setting is
off; if nothing qualifies either way, the post is skipped. You can also add **your own topic**: a name, the
words to search for in the news, and your own instructions for the AI, which
are added to the rules above for that topic only.

## Checking a post against this file

The AI review (`studio/prompts.py`, review_prompt) scores every post for
grounding, relevance, clarity, tone, safety and shareability (for a guide:
would someone save it to use again?), and the
points, reference sheet, guide items, steps, table, figure, quote and
takeaway are checked like the caption: anything not backed by the article
is a blocker. Plain code adds a "major" issue for any slide with too many
words, for news without key points, and for a guide with fewer than 3 sheet
lines, items, steps or table rows (`studio/slide_checks.py`), and for a
guide cover whose number does not match the guide or that says "free"
without the article saying so (`studio/cover_checks.py`), which sends the
post back for a rewrite.
