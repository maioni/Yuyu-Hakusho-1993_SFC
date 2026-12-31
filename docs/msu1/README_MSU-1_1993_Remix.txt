YU YU HAKUSHO (1993) (SFC) - MSU-1 REMIX
Which CD track (MP3/FLAC) matches each game .pcm file
=====================================================

1. HOW MSU-1 FINDS THE FILES
----------------------------
All files go in the SAME folder and share the SAME base name as the ROM:

    RomName.sfc        <- ROM with the MSU-1 patch applied
    RomName.msu        <- fighter voices (v4.3 or later); empty = SNES voices
    RomName-1.pcm      <- track 1
    RomName-2.pcm      <- track 2
    ...

Rules:
- The number comes after a hyphen, with no leading zeros: "-1", "-2", "-10"
  (never "-01").
- If you rename the ROM, rename the .msu and every .pcm the same way.
- A missing .pcm track falls back to the original SNES (SPC) music.
- The .msu file must exist, even if empty.

In the provided packs the base name is already:
    1993: YuYuHakusho1993_MSU1  (e.g. YuYuHakusho1993_MSU1-12.pcm)

Emulators with MSU-1 support: Snes9x, bsnes/higan, Mesen (Mesen2/MesenCE)
and Super ZSNES 0.201 or newer. The old ZSNES (1.51) does NOT support it.


2. MP3/FLAC DO NOT WORK JUST BY RENAMING
---------------------------------------
MSU-1 only reads .pcm: 16-bit, stereo, 44100 Hz PCM with an 8-byte header
("MSU1" + the loop point in samples). Each MP3/FLAC has to be CONVERTED to
.pcm, and only then given the name from the tables below.

Note: the CD tracks end with a fade-out and have no loop point. In this
pack each .pcm was converted from the CD (FLAC) and cut where the song
repeats, before the fade, with the loop point aligned to the sample.
All tracks come from the CD, with the volume matched to the SNES music.


3. TABLE - YU YU HAKUSHO (1993)
-------------------------------
REMIX pack: the CD only has remixes of 4 in-game songs (tracks 1 to 4). They
are .pcm files -2, -3, -4, -21 and -33 (opening); all the others are the same as in the
YuYuHakusho1993_MSU-1.zip pack.

Album: "Yu Yu Hakusho Game Music Ensemble"
The sound test has 28 songs (-1.pcm to -28.pcm).
- CD tracks 5-33: in-game songs.
- CD tracks 34-43: special-move sounds of characters and teams.
- CD tracks 1-4 and 44-47: remixes and vocal songs.

The game's sound test order is NOT the CD order. The table below was built
by comparing the audio of each CD track with the in-game recording.
Track 33 (We Shall Meet - Ending) is not in the sound test, but it plays at
the end of story mode: it is -32.pcm. The opening is also not in the sound test: it is -33.pcm and uses The First
Arena too. There is no -29, -30 or -31 (publisher logo and two short story
jingles): the CD does not have them, and the SNES plays them.

  .pcm                          CD track (MP3/FLAC)             Type
  ----------------------------  ------------------------------  -------------
  YuYuHakusho1993_MSU1-1.pcm    18. Choice                      loop
  YuYuHakusho1993_MSU1-2.pcm    2. The Second Arena [Killer Ver loop
  YuYuHakusho1993_MSU1-3.pcm    3. Battle [For Craftman]        loop
  YuYuHakusho1993_MSU1-4.pcm    1. The First Arena [Death Mix]  loop
  YuYuHakusho1993_MSU1-5.pcm    22. The Match Ends              plays once
  YuYuHakusho1993_MSU1-6.pcm    6. Hiei's Theme                 loop
  YuYuHakusho1993_MSU1-7.pcm    9. Kurama's Theme               loop
  YuYuHakusho1993_MSU1-8.pcm    5. Run!                         loop
  YuYuHakusho1993_MSU1-9.pcm    7. Spirit Wind                  loop
  YuYuHakusho1993_MSU1-10.pcm   8. Danger                       loop
  YuYuHakusho1993_MSU1-11.pcm   13. Uneasiness                  loop
  YuYuHakusho1993_MSU1-12.pcm   11. Phantom                     loop
  YuYuHakusho1993_MSU1-13.pcm   32. Sadness                     loop
  YuYuHakusho1993_MSU1-14.pcm   10. Reminiscence                loop
  YuYuHakusho1993_MSU1-15.pcm   14. Now, to Suicide Island      loop
  YuYuHakusho1993_MSU1-16.pcm   16. Gal's Theme                 loop
  YuYuHakusho1993_MSU1-17.pcm   17. Dark Martial Arts Meeting   loop
  YuYuHakusho1993_MSU1-18.pcm   20. Omen                        loop
  YuYuHakusho1993_MSU1-19.pcm   24. Kuwabara's Theme            loop
  YuYuHakusho1993_MSU1-20.pcm   25. Beautiful Demon Battler Suz loop
  YuYuHakusho1993_MSU1-21.pcm   4. Toguro 100% [Applause Mix]   loop
  YuYuHakusho1993_MSU1-22.pcm   26. Drunken Workman's Song      loop
  YuYuHakusho1993_MSU1-23.pcm   27. Zukkoke Commander           plays once
  YuYuHakusho1993_MSU1-24.pcm   28. Eye-Catch                   plays once
  YuYuHakusho1993_MSU1-25.pcm   15. Hot Battle! Fierce Battle!! plays once
  YuYuHakusho1993_MSU1-26.pcm   30. Can You Still Fight         loop
  YuYuHakusho1993_MSU1-27.pcm   23. Fanfare                     loop
  YuYuHakusho1993_MSU1-28.pcm   29. Looks Like We Lost the Flag plays once
  YuYuHakusho1993_MSU1-32.pcm   33. We Shall Meet (Ending)      plays once
  YuYuHakusho1993_MSU1-33.pcm   1. First Arena [Death Mix]      plays once
  YuYuHakusho1993_MSU1-34.pcm   (optional) secret tournament credits; without it, track 16 plays


4. EVERY CD TRACK, AND WHICH VERSION USES IT
--------------------------------------------
  CD track                               Original    Remix
  -------------------------------------  ----------  ----------
  01. The First Arena [Death Mix]        not used    -4 and -33
  02. The Second Arena [Killer Version]  not used    -2.pcm
  03. Battle [For Craftman]              not used    -3.pcm
  04. Toguro 100% [Applause Mix]         not used    -21.pcm
  05. Run!                               -8.pcm      -8.pcm
  06. Hiei's Theme                       -6.pcm      -6.pcm
  07. Spirit Wind                        -9.pcm      -9.pcm
  08. Danger                             -10.pcm     -10.pcm
  09. Kurama's Theme                     -7.pcm      -7.pcm
  10. Reminiscence                       -14.pcm     -14.pcm
  11. Phantom                            -12.pcm     -12.pcm
  12. Battle                             -3.pcm      not used
  13. Uneasiness                         -11.pcm     -11.pcm
  14. Now, to Suicide Island             -15.pcm     -15.pcm
  15. Hot Battle! Fierce Battle!!        -25.pcm     -25.pcm
  16. Gal's Theme                        -16.pcm     -16.pcm
  17. Dark Martial Arts Meeting          -17.pcm     -17.pcm
  18. Choice                             -1.pcm      -1.pcm
  19. The First Arena                    -4 and -33  not used
  20. Omen                               -18.pcm     -18.pcm
  21. The Second Arena                   -2.pcm      not used
  22. The Match Ends                     -5.pcm      -5.pcm
  23. Fanfare                            -27.pcm     -27.pcm
  24. Kuwabara's Theme                   -19.pcm     -19.pcm
  25. Demon Battler Suzuki's Theme       -20.pcm     -20.pcm
  26. Drunken Workman's Song             -22.pcm     -22.pcm
  27. Zukkoke Commander                  -23.pcm     -23.pcm
  28. Eye-Catch                          -24.pcm     -24.pcm
  29. Looks Like We Lost the Flag...     -28.pcm     -28.pcm
  30. Can You Still Fight                -26.pcm     -26.pcm
  31. Toguro 100%                        -21.pcm     not used
  32. Sadness                            -13.pcm     -13.pcm
  33. We Shall Meet (Ending)             -32.pcm     -32.pcm
  34. Yusuke                             not used    not used
  35. Kuwabara                           not used    not used
  36. Kurama                             not used    not used
  37. Hiei                               not used    not used
  38. Genkai                             not used    not used
  39. Suzaku                             not used    not used
  40. Makairokuyuukai Team               not used    not used
  41. Majouzukai Team                    not used    not used
  42. Uraotogi Team                      not used    not used
  43. Toguro Team                        not used    not used
  44. Smile Explosion [Hakusho Mix]      not used    not used
  45. The Homework Never Ends [SF]       not used    not used
  46. Give an Unbalanced Kiss [GM]       not used    not used
  47. Sayonara Bye Bye [Rag Mix]         not used    not used

Tracks 34-43 are special-move sounds, not voices, and have no version here.
Tracks 44-47 are anime song remixes that are not in the game.
