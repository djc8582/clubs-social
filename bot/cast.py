"""The dealer's voice and its limits (credits). The ElevenLabs account is shared, so both the account's own counter and this repo's ledger
(branch voice-cache) are asked before every read; over a limit, the day gets a second simple list instead."""
MODEL = 'eleven_v4'
CREDITS = {'eleven_v4': .55, 'eleven_v4_turbo': .28}
MONTH = 36000        # never past this on the account's own counter
NIGHT = 6000         # a runaway guard only (Dylan, Dec 28: just use the credits); MONTH and the plan's own limit still hold
SHOW_DAY = 350       # left for the other pages for every day until the reset
SAWYER = dict(name='Sawyer - Midnight Storyteller', id='8dEUmyPMdDdK91vboYih', why='gravel baritone', tempo=1.0, cap=.45, stability=.5, similarity=.8)
PAGES = {'dealer': dict(night=6000)}
