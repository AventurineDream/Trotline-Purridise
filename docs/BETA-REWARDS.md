# Beta tester rewards

Beta testers are thanked with a single-use code, which they redeem in the game under
**Pause → Settings → Beta rewards**. There are three tiers, and each includes the ones below it:

| Tier | Who gets it | Rewards |
| --- | --- | --- |
| 1 · Tester | Every beta tester | Beta Outfit Pack *(not in this build yet; see below)* |
| 2 · Contributor | Testers who submitted feedback | + four bonus songs |
| 3 · Champion | Testers who submitted three or more useful pieces of feedback | + the Golden Rubber Ducky Jet-ski |

The code is in `fishing/rewards.py` (tiers, codes, the ledger) and `fishing/sessionrewards.py`
(the Settings page). `scripts/make_reward_codes.py` makes codes.

## Issuing codes

The repository is public, so plaintext codes are never committed. The game ships only a
salted SHA-256 digest of each code in `fishing/assets/rewards/codes.json`. It checks a typed
code against those digests, and a digest cannot be turned back into a code.

1. Make the codes. They are written to a CSV **outside the repository**; the script refuses a
   path inside it.

   ```sh
   python3 scripts/make_reward_codes.py --tier 1 --count 60 --out ~/beta/tester-codes.csv
   python3 scripts/make_reward_codes.py --tier 2 --count 40 --out ~/beta/contributor-codes.csv
   python3 scripts/make_reward_codes.py --tier 3 --count 20 --out ~/beta/champion-codes.csv
   ```

2. Commit the updated `fishing/assets/rewards/codes.json` and ship a build that contains it.
   A build only accepts codes whose digests it carries.
3. Send each tester their own code. Each code is one tester's: see *Single use* below.

To check a code: `python3 scripts/make_reward_codes.py --check ABCD-EFGH-JKMN-PQRS`.
To count the manifest's codes by tier: `python3 scripts/make_reward_codes.py --summary`.

Codes can be made ahead of time and added to later builds. **Never remove a digest that may
already be with a tester**: codes already redeemed keep working, but one that is still unused
would stop working.

## The code format

A code is 16 characters, shown as `XXXX-XXXX-XXXX-XXXX`, in Crockford base 32 (digits and
capitals without I, L, O and U). Fifteen characters are random (75 bits from Python's
`secrets`), and the last is a check character, so most typos are caught before the code is
checked. Typing is forgiving: case, spaces and hyphens do not matter, and O, I and L read as
0, 1 and 1.

## Single use

Redeemed codes are recorded in `rewards.json`, beside the main save in the per-user app-data
folder. Every save slot on that computer shares it, so the jet-ski and the songs reach every
save there, including saves started later. A code works once per computer. If a code would
add nothing (all its rewards are unlocked already), it is refused **without** being used up,
so the tester can pass it on.

The game has no server, so it cannot stop the same code being used on a second computer.
Give each tester their own code so that a shared code can be traced. If this ever needs
enforcing, the code check in `Ledger.redeem` is where an online check would go.

Dev mode never redeems a code: the ledger is a real file, and Dev mode keeps its changes in
memory. Its **Preview beta rewards** command unlocks every reward for that run only, without
a code, for playtesting.

## The rewards

- **Beta Outfit Pack** (tier 1). Not in this build yet. Its entry in `rewards.REWARDS` has
  `available=False`, so a redeemed code records it and the Beta rewards page shows "Coming
  soon". When the pack is added, check `has_reward("beta_outfits")`; testers who already
  redeemed a code get it with no new code.
- **Four bonus songs** (tier 2): *Golden Ducky Bob*, *Thank-You Tide*, *Lantern Bug Hunt* and
  *Testers' Sunset Waltz* (`songs.BONUS`). Like the lake songs, they are composed in NumPy,
  each with its own timbre family. Once unlocked, they join the music rotation on every lake.
  If unlocked mid-rotation, they are shuffled into the current pass and are heard before the
  lake's own pieces repeat.
- **Golden Rubber Ducky Jet-ski** (tier 3, boat `golden_ducky`): a golden rubber duck you ride
  standing at handlebars. It is the fastest hull (11 m/s), has a jet drive that runs the
  shallows, and glows after dark. It carries three lines and a small livewell (30 lb before
  upgrades). It is never sold. The Boats tab lists it only once it is owned, and it then
  switches like any owned boat at every landing. Hull paint recolours the whole duck.

## Adding a reward later

Add a `Reward` to `rewards.REWARDS`, put its id in the tiers that carry it (`rewards.TIERS`),
and gate the content on `Session.has_reward(id)`. A reward that adds a boat sets `boat=` and
needs no other code: `rewards.grant_boats` adds it to every save, and the shop hides it until
it is owned.
