> **How it works now (2026-12-28), wherever the older plan below differs:** `tick.yml` is an always-on clock. Trial reels post by themselves and the Telegram group gets a copy (video, caption, account, link). They never go to followers on their own. On @clubs.create a casting call posts at 2:30 PM New York (with @nickbenakcasting invited as co-author) and a project post at 5 PM, then the group is told to add the song with Edit > Add audio. Culture carousels are only drawn (`"hold": true`) and never queued. Covers say just the word Clubs, no clover. The repo is public. Every evening the clock starts `make.yml` for the next day's casting reels.

# Plan for clubs-social

You're setting up automatic Instagram posting for two accounts that Dylan and I (Nick) run. The unzipped `clubs-social-kit` folder is next to you, with finished templates and sample posts. Use those templates. Don't redesign them.

## What it should do

| Account | What | How it goes out |
|---|---|---|
| @nickbenakcasting | Two casting reels a day, built from open projects on Clubs: one PS2 dealer and one simple list | Trial reel, automatic |
| @clubs.create | Two story videos a day | Trial reel, automatic |
| @clubs.create | Carousels (celeb and culture stories, casting posts) | Draft only. Sent to me on Telegram. I add the song and post it myself. |

Casting reels never go on @clubs.create. Story videos never go on @nickbenakcasting. Nothing ever publishes a carousel.

## Rules

1. **New private GitHub repo called `clubs-social`.** Keep it separate from `ugc-factory`, and don't change `ugc-factory`.
2. **No link to Clubs data.** No Supabase, no Clubs keys, no admin pages, no code from the Clubs repo, no user names or contact info. Project info comes only from pages anyone can open on clubsapp.org without signing in: `/find/<topic>` and `/p/<code>`.
3. **Never ask me to paste a key in chat.** Tell me the name, and I'll add it as a GitHub or Cloudflare secret myself.
4. **Nothing posts until I say "go live".** Build with posting switched off. Before you turn it on, show me one finished example of each kind and the exact schedule.
5. Never post the same thing twice. If a post might have gone through, check Instagram before trying again.
6. Don't pay for anything or turn on a paid plan without asking me.

## Start with what you need from me

Look at what already exists first (my `ugc-factory` repo, GitHub, Cloudflare). Then give me one short checklist, one step at a time, for only what's missing. Expect:

- A Telegram bot from @BotFather, and a chat with me in it (Dylan too if he wants)
- @nickbenakcasting and @clubs.create connected to the Meta app with permission to publish. Both must be Creator or Business accounts.
- Whether Trial Reels shows up on each account in the Instagram app. If one doesn't have it, stop and ask me. Don't post normal reels instead.
- The ElevenLabs key, for the dealer's voice

## How to build it

**Copy from `ugc-factory`:** `src/publishers/instagram.py` for posting (it already does trial reels through `trial_params`) and `studio/eleven.py` with the parts of `studio/cast.py` it needs for the voice. Read them before writing anything new. Give this repo its own voice cache and its own limit. The ElevenLabs account is shared, so if a read would go over the limit, make a second simple list that day instead of the dealer.

**Where things run:** GitHub Actions makes the videos. A small Cloudflare Worker handles Telegram and starts the jobs on time. Don't have GitHub check Telegram every few minutes, because a private repo has limited free minutes. Instagram needs a public link to fetch each video, so use a Cloudflare R2 bucket with random file names and delete files after 7 days. Work out the expected monthly minutes for two casting reels a day, and tell me whether it all fits in the free plans.

**Telegram:** only accept messages from our chat, and check Telegram's secret token on every request.

### Casting reels (@nickbenakcasting)

Make both reels the night before. Each day's two reels use different topics and different projects. Topics are things like NYC casting calls, Brooklyn film projects, online film projects or NYC music projects. Rotate them, and never run the same topic two days in a row. Swap which style goes out first each day, so we can compare them fairly. Then choose projects:

- Keep only projects that clearly need people, in the right place, posted in the last 45 days
- Skip anything whose shoot or deadline has passed, is closed, or is too vague to describe
- Skip people advertising themselves, events, ads, and Clubs' own posts
- Wait at least 4 days before using a project again, and never post the same set of projects twice
- Use 5. If only 3 or 4 are good, say 3 or 4 in the title. If fewer than 3, try the next topic. If no topic has enough, post one reel that day and tell me. Never pad it.
- Only state what the page says. Don't invent pay, dates or roles.

Get "who they need" from the page's "Looking for" tags and description. No AI writing is needed for this.

**Simple list:** `python casting-list/render.py list.json`. Copy the shape of `nyc.json`. About 14 seconds long. Build a folder of dark, film-still style photos from Pexels, one clear subject each, that match the topic. No posed stock photos.

**PS2 dealer:** `python casting-ps2/render.py list.json voice_dir out.mp4`. Copy `list.json` and `voice-sample/`. It needs one hello line, one line per project and one goodbye line, read by the voice called SAWYER in `cast.py`, model `eleven_v4`, using `eleven.read_lines`. Keep the hello and goodbye the same shape as the sample, and change the place and number. The template handles 3 to 5 projects. Give each card a matching picture (`img`), or use one of the two drawn ones (`"art":"mic"` or `"art":"tv"`).

**Caption:** the title, the numbered projects with who they need and where, then "Search the title on Clubs to apply. It's free." plus 3 to 5 fitting hashtags.

**Approval:** for the first 7 days, send me both reels on Telegram with Approve and Skip buttons, and post only if I tap Approve. After that, ask me whether to make it automatic. Once it is, still send me each one an hour before with a Skip button.

### Story videos (@clubs.create)

I have four finished videos from Dylan: `clubs_A` to `clubs_D`. Put them in a queue and post two a day as trial reels. Write each caption from what's actually in the video. Never repeat a video. Tell me on Telegram when 4 or fewer are left, and stop when the queue is empty. I can add more by sending the bot a video. Four videos only last two days, so before going live, ask me whether the next batch is ready. If it isn't, start @nickbenakcasting first.

### Carousels (@clubs.create, drafts only)

The template is `carousel/render.py`. Read `carousel/README.md` and match `carousel/samples/`. Celeb and culture stories are 12 slides. Casting posts are 8.

1. **Casting posts:** make 2 a week from one good project each, picked with the same rules as above. Use a photo that makes sense for that project.
2. **Celeb and culture stories:** I'll ask you here in Claude for one, like "make the next story about X". Research it, back every fact with two reliable sources, and save the text to the repo. The story is always how someone got from their dorm or early days to success by working with other people. Then the bot asks me for the cover photo and any others it needs, and I send them back. Don't use AI pictures of real people.
3. **When it's finished:** the bot sends me all the slides in order as full-quality files, with the caption as its own message so I can copy it, and "Draft ready. Add a song and post." Instagram doesn't let outside tools save drafts inside its app, so this Telegram message is the draft.
4. Add Done and Redo buttons. If I tap Redo, ask me what to change.

Fonts (from Nick, 2026-12-28): cover headline and the "Clubs" wordmark are Boston Angel; the small label is Anantason UltraExpanded Bold. The template still uses stand-ins until the font files are in `carousel/fonts/`. Still needed: the original logo and the two fixed end slides.

## Tracking

Once a week, send one Telegram message with views, shares, saves and follows for each trial reel, split by PS2 or list, topic, and story video. Say which is winning. Let Instagram share a trial with everyone when it does well (`SS_PERFORMANCE`).

If any job fails, message me in plain words with what broke. Add `/status`, `/pause` and `/resume` to the bot.

## Order

1. Check what exists and give me the checklist
2. Repo, Telegram bot, and one test message
3. Simple list from today's real projects, sent to me on Telegram
4. PS2 dealer the same way
5. Casting carousel draft on Telegram
6. Story video queue
7. Show me the schedule, wait for "go live", then post one trial reel to each account and check that it really went out as a trial

To start, post casting reels at 12 PM and 6 PM, and story videos at 1 PM and 8 PM, New York time. We can move them once we have numbers.
