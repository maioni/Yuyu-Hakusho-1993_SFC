YU YU HAKUSHO (1993) (SFC) - MSU-1 ANIME
Songs from the anime in place of the game music
=====================================================================

1. WHAT IT IS
-------------
The same v5.0 MSU-1 patch (same .sfc and same .msu, with the improved voices).
Only the music changes: the .pcm files come from the anime soundtrack.
The audio is NOT included. You make the .pcm files from your own CDs.


2. THE SONGS
------------
  OST1 = Yu Yu Hakusho Original Soundtrack
  OST2 = Yu Yu Hakusho Original Soundtrack Vol. 2 ~Makai no Tobira-hen~
  SB   = Yu Yu Hakusho Smile Bomb (vocal songs)

  .pcm  Where it plays          Song                        CD    Track   From    Type
  --------------------------------------------------------------------------------------
  -1    Menus and select        Give Me an Unbalanced Kiss  OST2  12      0:30    loop
  -2    Second arena            A Time to Fight             OST1  03      2:05    loop
  -3    First fights            The Battle's Beginning      OST2  06      0:00    loop
  -4    First arena             Time Limit                  OST1  09      1:58    loop
  -6    Hiei fight              Hiei's Theme                OST1  04      0:00    loop
  -7    Kurama fight            Kurama's Theme              OST1  05      0:00    loop
  -8    Rush                    Door of the Demon World     OST2  02      1:10    loop
  -9    Serious talk            I Can't Forgive You!        OST2  04      0:00    loop
  -10   Danger                  Confrontation               OST2  07      2:00    loop
  -11   Tension                 Yusuke's Theme              OST1  02      0:00    loop (0:30)
  -12   Mystery                 The Battle's Beginning      OST2  06      0:40    loop
  -13   Sadness                 It's All Over               OST2  10      0:00    loop
  -14   Memory                  Kurama's Theme              OST1  05      0:50    loop
  -15   Trip to the island      Risking One's Life          OST2  08      0:00    loop
  -16   Botan on the boat       Botan's Theme               OST1  08      0:00    loop
  -17   Tournament scenes       Time Limit                  OST1  09      0:30    loop
  -18   Before a fight          Confrontation               OST2  07      2:29    loop
  -19   Kuwabara                Kuwabara's Theme            OST1  06      0:00    loop
  -20   Suzuki                  The Homework Never Ends     OST1  12      0:00    loop
  -21   Toguro 100%             The Fight's End             OST2  09      2:30    loop
  -25   Hidden tournament       Monster Suite               OST1  10      2:00    plays once
  -26   Game Over               Romantic                    OST1  11      0:00    plays once
  -27   Hidden tournament win   Yusuke's Theme              OST1  02      0:32    loop
  -32   Story ending            Sayonara Bye Bye            SB    04      0:00    plays once
  -33   Opening                 Koenma's Theme              OST1  07      0:00    plays once
  -34   Hidden credits          The Homework Never Ends     OST1  12      0:00    loop

"From" is the point of the track where the song starts in the game. Tracks not listed
here (short jingles) come from the original set.


3. HOW TO MAKE THE .PCM FILES
-----------------------------
You need Python 3 with numpy, ffmpeg, and the tracks as FLAC, WAV or MP3 with the
track number first in the name (e.g. "09. Time Limit.flac"), one folder per CD.

    python3 tools/msu1/anime93.py songs_folder original_folder output

original_folder is the original set (README_MSU-1_1993.txt): it gives the reference
volume. Then copy any missing .pcm from it. The start points were set on these CD
editions; check the times if yours is different.


4. FILES
--------
All in the SAME folder with the SAME base name:

    YuYuHakusho1993_MSU1.sfc       ROM with the MSU-1 patch
    YuYuHakusho1993_MSU1.msu       voices
    YuYuHakusho1993_MSU1-1.pcm     track 1, and so on up to -34

If a .pcm is missing, the SNES music plays (without -34, the hidden tournament credits
play -16). With only the .sfc and the .msu you get the improved voices with the
cartridge music.
