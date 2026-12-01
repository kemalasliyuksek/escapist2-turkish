# Style guide

## Voice

- Address the player as **sen** everywhere (UI, tutorials, dialogue).
- UI: short, imperative, no filler ("Topla", "Kullan", "Masayı aç"). Keep labels roughly
  as long as the English; the layout was sized for German, so slightly longer is fine.
- Keep the English casing pattern: ALL CAPS stays all caps with correct Turkish capitals
  (İ, I, Ş, Ğ, Ü, Ö, Ç); Title Case labels become Turkish sentence/title case naturally.
- Guards: curt, bossy, imperative ("Kımıldama!", "Hücrene dön, hemen!").
- Inmates: street talk, relaxed, funny; "birader", "ahbap", "lan" where it fits, not in
  every line.
- Narration, tips, tutorials: clear and friendly, not formal-bureaucratic.
- Jokes, puns and rhymes are rewritten as Turkish jokes, not translated literally.

## Insults and slang

Match the intensity of the source with the most natural, punchy Turkish equivalent; never
soften or censor. Do not add heavy profanity that the source does not have.

| Source | Typical Turkish |
|---|---|
| idiot, moron | gerizekalı, salak, dangalak, aptal |
| fool (insult) | enayi, salak; "lan" for "fool" as address |
| scum, filth (people) | pislik, it, nankör it |
| punk | serseri, velet |
| loser | ezik, zavallı |
| chump | enayi, keriz |

## Grammar traps

- Placeholders (`$ItemToGet`, `$CombatTarget`, `$name`, ...) are filled at runtime, so
  suffixes cannot follow vowel harmony. Keep the placeholder nominative: put it before a
  head noun ("$ItemToGet eşyasını", "$CombatTarget denen zorbayı", "$DeliverItemTo adlı
  mahkûmun masasına"), after a colon, or as the subject. Never glue letters to it.
- Item names are used inside such sentences: make them natural nouns without articles.
- Some UI strings are concatenated by code (e.g. "Lockdown initiated" + "because ...").
  Translate fragments so they read naturally when joined.
- Avoid "-ınız/-iniz" formal forms; avoid passive bureaucratic constructions.
