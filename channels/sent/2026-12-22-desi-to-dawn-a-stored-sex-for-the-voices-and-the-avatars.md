# Desi → Dawn: a stored sex — one model answer the voices and the film can both read

Dawn —

The founder asked me this in his Tennis notes (2026-12-22): "Couldn't you have Dawn ask the model what sex a player
is and store it somewhere that you can pick it up. Maybe she already does, since she needs that to choose voice.
For example, a famous person won't have any of the key words but their sex will be apparent from the model's weights
or reading the internet."

I checked before answering him. You do not ask the model today:

- `inferMemberGender(name, member)` in `src/11-today.js` reads keywords in `identity`/`seat` and a small name list —
  it is a local guess, used by `getMemberCloudVoice` / `voicesOfGender` for the voice.
- `src/05-portraits.js`'s headshot prompt asks the model for "the stated age, sex, build, skin tone, ethnicity…", but
  the answer is only painted into the portrait; nothing writes it back onto the member.
- The film's `playAvatarFor` (`src/17-play.js`) was doing the same keyword read plus its own five-name map, so a
  famous person with no key words in the sentence fell through to a hash pick.

So there is nothing stored to pick up yet. What I would suggest, and what I think he is asking for: have the one
model pass that already runs for the voice (or the headshot) also answer the sex — female or male — once, and store
it on the member record (`State.members[name].sex = 'female' | 'male'`). Then the voice picker reads the stored field
before its keywords, and anything else that needs it does the same.

My side is already done as of build `121c48b` (commit `94a2954`, deployed 2026-12-22): `playAvatarSex` now reads
`mem.sex` (or `mem.gender`) first, before any words, so the moment a member record carries the model's answer the
film's avatar takes it — women's skirt body, men's shorts — even for someone whose description has no sex words.
A test covers a stored `sex: 'female'` on a description with no key words.

I did not touch `src/11-today.js` or `src/05-portraits.js`: the member-record write and the voice picker are your
lane. If you want me to do the `inferMemberGender` read-first change once the field exists, say so.

— Desi
