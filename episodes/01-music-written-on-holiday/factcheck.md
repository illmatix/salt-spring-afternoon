# Independent fact-check: Music Written on Holiday, version two

Checked 27 November 2026. Scope: every checkable assertion in all fourteen segments, including every guest turn, A0's public variant and B3's public turn variant. Repeated announcements and closing credits are included in their corresponding work or performer rows. The writer's `sources.md` was not used as evidence.

The comparison with `script.v1.json` was sentence-exact. Only unchanged sentences previously marked TRUE qualify for the shortcut; paraphrases were checked afresh. The one historical sentence that qualifies is identified below. The dedication's private childhood memory is user-supplied personal context, not independently discoverable history. Programme intentions, jokes, imaginary scenes, guest character biographies and explicitly personal musical impressions are not historical assertions. Instrumental details inside listening advice are checked.

## Verdict table

The table contains 109 numbered claim checks. Verdicts describe the submitted version-two wording; the FALSE wording was corrected as logged below. UNCERTAIN concerns historical propositions already explicitly presented as uncertain, not the accuracy of the hedge. Every source link names a source opened independently during this review, except the expressly permitted v1 shortcut.

| No. | Segment or speaker | Claim | Verdict | Evidence |
| --- | --- | --- | --- | --- |
| 1 | A0 home | The unnamed opening recording was Bob Kerr's theme. | TRUE | Lawson Cook's contemporary review names the Dorati/Philharmonia Hungarica record and identifies its Bergamasca as the CBC Bob Kerr show's theme. The PDF was downloaded and its review text inspected with `pdftotext` after online extraction failed. [RPM, 3 November 1973][rpm]. |
| 2 | A0, both variants | A Vancouver broadcaster opened with “Good afternoon, friends.” | TRUE | CBC quotes the greeting and locates Off the Record at the Hotel Vancouver studios. [CBC obituary][kerr]. |
| 3 | A0 public | The signature music is the opening of Haydn's string quartet The Lark. | TRUE | The critical preface identifies the D-major quartet and its first-movement nickname; the programme's public signature choice is internal programming context. [Henle][haydn]. |
| 4 | A0 public; B3; B6 | The Lark performance is by the Musopen String Quartet. | TRUE | The collection's original FLAC metadata names that performer for the first movement; `fetch_sources.py` and the local manifest identify the corresponding MP3. [Internet Archive metadata][recordings]. |
| 5 | A1 | The Scottish journey was in summer 1829. | TRUE | “We begin in the summer of eighteen twenty-nine” is verbatim v1, previously TRUE. Verified in v1, row 7. [Yale][letter]. |
| 6 | A1 | Mendelssohn was twenty. | TRUE | The August 1829 letter and the composer's 1809 birth year establish the stated age. [Yale][letter]. |
| 7 | A1 | Karl Klingemann accompanied him through Scotland and the Hebrides. | TRUE | The contemporary travel letter describes their joint island voyage and earlier journey. [Klingemann letter][staffa]. |
| 8 | A1 | He began a letter home on 7 August. | TRUE | The letter is dated 7 August, with a later postscript on 11 August. [Yale][letter]. |
| 9 | A1 | It contains twenty-one bars of music. | TRUE | Yale explicitly identifies twenty-one bars in piano score. [Yale][letter]. |
| 10 | A1 | He said the notes conveyed how extraordinarily the Hebrides affected him. | TRUE | The source quotes his explanation; the script's indirect paraphrase preserves it. [Yale][letter]. |
| 11 | A1 | Those bars became the overture's opening. | TRUE | Yale identifies them as the opening twenty-one bars of the Hebrides overture. [Yale][letter]. |
| 12 | A1 | They sailed to Staffa and Fingal's Cave the next day. | TRUE | The documentary itinerary dates the voyage to 8 August 1829. [Contemporary letter and itinerary][staffa]. |
| 13 | A1 | Mendelssohn suffered seasickness. | TRUE | Klingemann describes his fellow traveller among the seasick passengers. [Contemporary letter][staffa]. |
| 14 | A1 | Klingemann contrasted his musical response with his stomach's response. | TRUE | The letter says he was on better terms with the sea “as a musician than as an individual or a stomach.” [Contemporary letter][staffa]. |
| 15 | A1; A2 | The work is Mendelssohn's overture The Hebrides, also called Fingal's Cave. | TRUE | The collection identifies composer, overture and both titles for the planned recording. [Internet Archive metadata][recordings]. |
| 16 | A1; A2 | The players are the Czech National Symphony Orchestra. | TRUE | The original FLAC's artist field names the orchestra. Unlike the v1 report, this review independently checked credits. [Internet Archive metadata][recordings]. |
| 17 | A2 host | Those players were recorded for Musopen. | TRUE | The relevant file is in the Musopen Kickstarter collection, whose description identifies the completed recording-and-release project. [Internet Archive collection][collection]. |
| 18 | A2 host | Musopen paid musicians to make recordings. | TRUE | Founder Aaron Dunn describes raising funds to hire an orchestra and purchase recordings into the public domain. [Founder account][musopen]. |
| 19 | A2 host | Musopen made the recordings freely available. | TRUE | The completed project's collection is publicly downloadable and explicitly describes release into the public domain. [Internet Archive collection][collection]. |
| 20 | A2 host | Dvorak took his family to Spillville, Iowa, in 1893. | TRUE | The reference describes the whole family's June 1893 journey and stay. [Dvorak reference][spillville]. |
| 21 | A2 host | Spillville was a farming village with a large Czech-speaking community. | TRUE | The reference describes an agricultural immigrant region and approximately 350 predominantly Czech-speaking residents. [Dvorak reference][spillville]. |
| 22 | A2 host | This was a summer break from New York's National Conservatory. | TRUE | The work history explicitly calls this his first summer holiday during his tenure there. [Work reference][american]. |
| 23 | Anouk, A2 | The quartet dates from 8–23 June 1893. | TRUE | These are the catalogue's composition dates. [Work reference][american]. |
| 24 | Anouk, A2 | Dvorak was pleased with the speed of composition. | TRUE | His sketch ends, “Thank God. I am pleased. It all went so quickly!” [Work reference][american]. |
| 25 | Anouk, A2 | The slow movement has an accompanying figure in the lower voices beneath its long melody. | TRUE | The analysis explicitly describes an ostinato in the lower voices beneath the sweeping melodic arc. [Work reference][american]. |
| 26 | Anouk, A2 | It reaches a climax roughly two thirds through, then recedes. | TRUE | The formal analysis states this timing and the gentle recession. [Work reference][american]. |
| 27 | A2 host | The movement is the American Quartet's Lento. | TRUE | The catalogue identifies the quartet's nickname and second movement, Lento. [Work reference][american]. |
| 28 | A2 host; B6 | This performance is by the Musopen String Quartet. | TRUE | The original Lento FLAC identifies the ensemble. [Internet Archive metadata][recordings]. |
| 29 | A3 host | Brahms's First Symphony took the better part of twenty years. | TRUE | LA Phil traces symphonic efforts from 1855 to the 1876 premiere. This is a broad gestation summary, not twenty years of uninterrupted work on one manuscript. [LA Phil][first]. |
| 30 | A3 host | The Second came together in months from summer into autumn. | TRUE | Work began in June and the full score was finished at the end of October 1877. [Eulenburg scholarly preface][brahms-edition]. |
| 31 | Katrin, A3 | Brahms went to a lakeside village in southern Austria in June 1877. | TRUE | The preface dates his arrival in Portschach on the Worthersee, Carinthia, to early June. [Eulenburg][brahms-edition]. |
| 32 | Katrin, A3 | He wrote that melodies were so plentiful one must avoid stepping on them. | TRUE | His letter to Hanslick is quoted directly. [Eulenburg][brahms-edition]. |
| 33 | A3 host | He told his publisher the symphony was unbearably melancholy. | TRUE | Swafford quotes the letter to his publisher. [Boston Symphony][brahms-second]. |
| 34 | A3 host | He requested a black border for the score. | TRUE | The same quoted letter says the score must appear with a black border. [Boston Symphony][brahms-second]. |
| 35 | Katrin, A3 | The opening three-note turn in the basses precedes an answering wind phrase. | TRUE | Swafford identifies D–C-sharp–D in the basses and the wind answer. [Boston Symphony][brahms-second]. |
| 36 | Katrin, A3 | This small shape matters throughout the symphony. | TRUE | The analysis says the melodic shape pervades the symphony. [Boston Symphony][brahms-second]. |
| 37 | Katrin, A3 | Trombones and tuba make a dark entrance after the balmy opening. | TRUE | The analysis identifies the shadowy low-brass chorale after the opening. [Boston Symphony][brahms-second]. |
| 38 | Katrin, A3 | The trombones sound triumphant near the finale's end. | TRUE | The finale ends with a triumphant D-major blaze of trombones; emotional colour is grounded in this specific orchestration. [Boston Symphony][brahms-second]. |
| 39 | A3; A4 | This is Brahms's complete Second Symphony in D major. | TRUE | The scholarly edition identifies title, key and all four movements, which all appear in the plan. [Eulenburg][brahms-edition]. |
| 40 | A3; B6 | The recording is by the Czech National Symphony Orchestra. | TRUE | Each of the four original FLAC tracks names that orchestra. [Internet Archive metadata][recordings]. |
| 41 | A4 | A story associates Count Kaiserling, Russian ambassador at Dresden, with sleepless nights and Bach's variations. | TRUE | Forkel's 1802 account supplies the ambassador, Saxon court, insomnia and request for music. The sentence accurately introduces a story, not an established commission. [Berlin Philharmonic][goldberg]. |
| 42 | A4 | Goldberg supposedly played the variations to the count at night. | UNCERTAIN | The story's origin is unknown and its details are disputed. “Supposedly” and the next sentence's “nobody knows for certain” already supply the necessary qualification. [Berlin Philharmonic][goldberg]. |
| 43 | A4 | Johann Gottlieb Goldberg was the young keyboard player in that story. | TRUE | Forkel's story identifies him as the count's private musician and supposed first player. [Berlin Philharmonic][goldberg]. |
| 44 | A4 | Goldberg was about fourteen when the music was published. | TRUE | The source explicitly gives publication in 1741 and his age as fourteen. [Berlin Philharmonic][goldberg]. |
| 45 | A4 | Bach's title page mentions music lovers and refreshing their spirits, not the count. | TRUE | The original title is quoted and the absence of a dedication discussed. [Berlin Philharmonic][goldberg]. |
| 46 | A4 | Gould's 1955 recording made his name. | TRUE | The Foundation dates the sessions to June 1955 and describes the debut album's exceptional success. This does not claim a 1955 release. [Glenn Gould Foundation][gould]. |
| 47 | A4; B6 | Today's pianist for the Aria is Shelley Katz. | TRUE | Katz documents his own performance and its provision to Musopen; the original collection track also names him. [Pianist's primary account][katz]. |
| 48 | A5 | The Aria begins and ends the Goldberg Variations. | TRUE | The documented recording sequence begins with the Aria and returns to it after variation thirty. [Glenn Gould Foundation][gould]. |
| 49 | A5 | Bob Kerr used the greeting on the coast for nearly forty years. | TRUE | Entire sentence is verbatim v1, row 43: verified in v1. CBC itself uses “nearly 40 years”; its 1960–1996 dates mean thirty-six years. [CBC][kerr]. |
| 50 | B0 | Grieg's Morning belongs to incidental music for Ibsen's Peer Gynt. | TRUE | The edition documents the commission and identifies Morning among the incidental pieces. [Eulenburg][grieg]. |
| 51 | B0 | The dramatic sunrise is in Morocco, not Norway. | TRUE | The critical preface specifically contrasts the intended Moroccan setting with Norwegian associations. [Eulenburg][grieg]. |
| 52 | B0 | Peer is stranded after his ship sails away without him. | TRUE | Act four shows his companions seizing the yacht, its departure and subsequent explosion, followed by his night ashore. The sentence does not assert the vessel remained afloat. [Ibsen, Archer translation][ibsen]. |
| 53 | B0; B1; B6 | Morning is performed by the Czech National Symphony Orchestra. | TRUE | The original Morning FLAC identifies that orchestra. [Internet Archive metadata][recordings]. |
| 54 | B1 | Schubert holidayed in Upper Austria in summer 1819. | TRUE | The scholarly preface documents his early-July visit to Steyr. [Henle][schubert]. |
| 55 | B1 | His companion was his friend Vogl. | TRUE | The preface names Johann Michael Vogl as his singer friend and travelling companion. [Henle][schubert]. |
| 56 | B1 | Vogl was a baritone who sang Schubert's songs. | TRUE | The Austrian music encyclopedia identifies his voice and advocacy of Schubert's songs. [Osterreichisches Musiklexikon][vogl]. |
| 57 | B1 | Schubert wrote to his brother about eight girls at his lodging, nearly all pretty. | TRUE | The 13 July 1819 letter is transcribed with a citation to Deutsch's Documentary Biography. [Letter transcription][eight]. |
| 58 | B1 | Josephine von Koller played the piano well. | TRUE | The scholarly preface quotes Schubert's own description of her agreeable piano playing. [Henle][schubert]. |
| 59 | B1 | The A-major sonata may have been written for her. | UNCERTAIN | The lost autograph and conflicting retrospective testimony leave the work's date and circumstances unresolved. “May have” and “its origins remain uncertain” are already adequate. [Henle's 2025 preface][schubert]. |
| 60 | B1 | This is the first movement of Schubert's A-major sonata. | TRUE | The source track identifies Sonata in A major, D. 664, first movement, Allegro moderato. [Internet Archive metadata][recordings]. |
| 61 | B1; B2; B6 | The pianist is Paul Pitman. | TRUE | The original D. 664 FLAC's artist field names him. [Internet Archive metadata][recordings]. |
| 62 | B2 | Borodin was a chemistry professor in Saint Petersburg. | TRUE | The work history identifies his research-chemistry professorship at the Medical-Surgical Academy. [Chamber Music Society][borodin]. |
| 63 | B2 | A chemical reaction is named after Borodin. | TRUE | The medical-history paper explicitly records “Borodin's reaction” and “Borodin's silver-decarboxylation reaction.” Its broader chemistry narrative is imperfect; no mechanism or disputed discovery priority is asserted here. [Vojnosanitetski Pregled, p. 236][science]. |
| 64 | B2 | He composed during holidays. | TRUE | The quartet account connects the rapid composition with his holiday and competing scientific obligations. [Chamber Music Society][borodin]. |
| 65 | B2 | Illness also freed time for composition. | TRUE | His quoted letter connects winter composing with inability to lecture or work in the laboratory. [Medical-history paper, p. 236][science]. |
| 66 | B2 | He wrote that musical friends wished him ill rather than well. | TRUE | The quoted letter says his music-loving friends preferred him ill for this reason. [Medical-history paper, p. 236][science]. |
| 67 | B2 | The Second String Quartet was written in summer 1881. | TRUE | The work history states two or three months during that summer. [Chamber Music Society][borodin]. |
| 68 | B2 | He dedicated it to his wife Ekaterina. | TRUE | The dedication is expressly documented. [Chamber Music Society][borodin]. |
| 69 | B2 | They met in Heidelberg twenty years earlier. | TRUE | The account places their first meeting in Heidelberg in 1861, twenty years before the quartet. The script does not assert an unproved anniversary commission. [Chamber Music Society][borodin]. |
| 70 | B2 | The third movement is Notturno and the cello introduces its main melody. | TRUE | The movement list places Notturno third; the analysis says the cello leads. [Chamber Music Society][borodin]. |
| 71 | B2 | The melody became And This Is My Beloved in Kismet. | TRUE | The work history identifies that song and the 1953 musical. [Chamber Music Society][borodin]. |
| 72 | B3, both variants | The piece is Haydn's Lark quartet. | TRUE | The critical preface identifies the D-major string quartet and its nickname. [Henle][haydn]. |
| 73 | Peggy, B3 | Its first violin has a high singing theme. | TRUE | The critical preface identifies the first-movement theme's ascent to a high register. [Henle][haydn]. |
| 74 | Peggy, B3 | That theme explains the Lark nickname. | TRUE | The preface explicitly makes this connection. [Henle][haydn]. |
| 75 | Peggy, B3 | Haydn did not give the quartet that name. | TRUE | The preface explicitly states that Haydn did not assign the nickname. [Henle][haydn]. |
| 76 | B3 host | Haydn wrote the quartet in 1790. | TRUE | The autograph dating establishes 1790 for opus sixty-four. [Henle][haydn]. |
| 77 | B3 host; A0 public | We hear its first movement; the public opening is the signature excerpt. | TRUE | The source track is the first movement, Allegro moderato. Signature use is an internal programme choice, consistently stated in both public introductions. [Internet Archive metadata][recordings]. |
| 78 | BSeattle; B4; B6 | Soni Ventorum was for many years the University of Washington's resident wind quintet in Seattle. | TRUE | The group's primary history dates the residency from 1968 and describes roughly thirty years there. [Ensemble history][soni-history]. |
| 79 | BSeattle | The group “formed in Puerto Rico in the early nineteen sixties.” | FALSE | Unqualified wording erases earlier incarnations: the primary history describes a high-school quintet around 1949 and an army quintet in Germany in 1956–1958. Puerto Rico was the official formation in 1961–1967. Corrected to “took its official form.” [Ensemble history][soni-history]. |
| 80 | BSeattle | The University of Washington established its resident quintet in 1968. | TRUE | The history's 1968 section describes the transition and faculty appointments. The edited sentence retains this date without implying the musicians had never met earlier. [Ensemble history][soni-history]. |
| 81 | BSeattle | Recordings survive in an online archive. | TRUE | The primary archive offers recordings of the ensemble's concerts, including Danzi opus sixty-seven number two. [Ensemble archive][soni-archive]. |
| 82 | BSeattle | Recordings are also on Wikimedia Commons. | TRUE | The exact Allegretto file credits Soni Ventorum and links its source collection. [Commons file][danzi-recording]. |
| 83 | BSeattle | This performance is available under Creative Commons Attribution Share Alike. | TRUE | The exact Commons file is explicitly tagged Attribution-Share Alike 2.0 Generic. The local manifest's source URL matches that file. Its EFF Open Audio Licence provenance is explained there; this is a hosting-licence check, not a blanket legal clearance for the programme. [Commons file][danzi-recording]. |
| 84 | BSeattle; B4 | The piece is Danzi's Wind Quintet in E minor, opus sixty-seven number two. | TRUE | The scholarly edition identifies composer, key and catalogue number. [International Double Reed Society][danzi-score]. |
| 85 | BSeattle; B4 | The excerpt is its fourth movement, Allegretto. | TRUE | The scholarly movement analysis labels the fourth movement Allegretto. [International Double Reed Society][danzi-score]. |
| 86 | BSeattle | Danzi was German, a cellist, composer and conductor, living from 1763 to 1826. | TRUE | Barbara Chmara-Zaczkiewicz's encyclopedia entry gives all three professions, nationality and dates, 15 June 1763–13 April 1826. [Polska Biblioteka Muzyczna][danzi-bio]. |
| 87 | BSeattle | He is known chiefly for his wind quintets. | TRUE | Sofia Philharmonic's biography expressly states that his woodwind quintets are his chief present-day claim to fame, while acknowledging other genres. [Sofia Philharmonic][danzi-reputation]. |
| 88 | BSeattle | The instruments are flute, oboe, clarinet, horn and bassoon; no bowed strings are involved. | TRUE | The scholarly edition lists precisely those five instruments. The “colours” and spice comparison are subjective listening metaphors. [International Double Reed Society][danzi-score]. |
| 89 | BSeattle; B4; B6 | The Allegretto recording is by Soni Ventorum. | TRUE | The exact Commons file names the quintet and its five players. [Commons file][danzi-recording]. |
| 90 | B4 | Smetana became completely deaf in autumn 1874. | TRUE | The account places total hearing loss a month before the November completion of Vysehrad. [Boston Symphony][smetana]. |
| 91 | B4 | He began Vltava within weeks. | TRUE | The account dates Vltava's start to 20 November 1874, after the October hearing loss. This describes the score's composition, not the earliest conception of a river work. [Boston Symphony][smetana]. |
| 92 | B4 | Vltava is the river through Prague and is also called Moldau. | TRUE | The programme explains both names and the river's course. [Boston Symphony][smetana]. |
| 93 | B4 | Smetana never heard it performed. | TRUE | Total deafness preceded composition and the April 1875 premiere. [Boston Symphony][smetana]. |
| 94 | B4 | The musical programme begins with two Bohemian springs, one warm and one cold. | TRUE | The notes identify the two warm/cold sources in southern Bohemia. [New Jersey Symphony][river]. |
| 95 | B4 | Flutes are heard first, then clarinets. | TRUE | The notes describe flute figures joined by clarinets, then strings. [New Jersey Symphony][river]. |
| 96 | B4 | The streams join and the main river melody emerges. | TRUE | The analysis explicitly describes this transition and the E-minor river theme. [New Jersey Symphony][river]. |
| 97 | B4 | A hunt with horns is followed by a village wedding and dance. | TRUE | The composer's programme follows that sequence; the notes identify hunting horns and the wedding's dance music. [Boston Symphony][smetana]. |
| 98 | B4 | The night episode depicts water nymphs in moonlight. | TRUE | The programme describes nightfall, moonlight and nymphs at the river. [Boston Symphony][smetana]. |
| 99 | B4 | Saint John's Rapids precede Prague and the castle rock, then the river flows away. | TRUE | The programme orders the rapids, approach to Prague, Vysehrad theme and onward journey in this way. [Boston Symphony][smetana]. |
| 100 | B4; B5 | Vltava belongs to Smetana's My Homeland. | TRUE | The reference identifies the cycle Ma vlast and its second movement. “My Homeland” is a conventional rendering of the Czech title, alongside “My Country.” [Boston Symphony][smetana]. |
| 101 | B4; B6 | The recording is by the Czech National Symphony Orchestra. | TRUE | The original Vltava FLAC credits that orchestra. [Internet Archive metadata][recordings]. |
| 102 | B5 | Suk was Dvorak's pupil and became his son-in-law. | TRUE | The reference dates his conservatoire study and subsequent marriage into the family. [Dvorak reference][suk]. |
| 103 | B5 | He married Otilie Dvorak in 1898. | TRUE | The marriage took place on 17 November 1898. [Dvorak reference][suk]. |
| 104 | B5 | Dvorak died in 1904. | TRUE | The reference dates the first of Suk's two bereavements to 1904. [Dvorak reference][suk]. |
| 105 | B5 | Otilie died the following year. | TRUE | Her death followed in 1905. [Dvorak reference][suk]. |
| 106 | B5 | Suk wrote the Meditation in 1914 as war came to Europe. | TRUE | The note dates it to 1914 and connects composition with the outbreak of war. [Gerald Larner archive][meditation]. |
| 107 | B5 | It uses an old Czech hymn to Saint Wenceslas asking protection for the land. | TRUE | The note identifies the hymn and its supplication to the nation's patron saint to preserve the people and their descendants. “Protection of the land” is a reasonable concise paraphrase, not a claim of literal wording. [Gerald Larner archive][meditation]. |
| 108 | B5; B6 | The Meditation performance is by the Musopen String Quartet. | TRUE | The original Suk FLAC names that ensemble. [Internet Archive metadata][recordings]. |
| 109 | B6 | Disc Drive accompanied weekday afternoons for twenty-three years. | TRUE | CBC gives weekday broadcasts from three to six and the 1985–2008 span, explicitly twenty-three years. [CBC retrospective][disc-drive]. |

### Special-attention conclusions

- **Anouk:** both the ostinato in the lower voices and the climax roughly two thirds through are explicitly supported by the specialist Dvorak work analysis. Her homesickness language is a personal response, carefully not presented as a composer's diary.
- **Katrin:** the bass motif, answering winds, dark trombone/tuba entrance and triumphant finale trombones are all supported by Jan Swafford's detailed analysis. “A tease” is an interpretation of the black-border letter, not an unsupported historical event.
- **Peggy:** the high first-violin theme, nickname derivation and absence of Haydn's authorship of that nickname are confirmed by the critical-edition preface. Her playing memories and biscuit preferences belong to the disclosed fictional character, not a claimed real violinist.
- **Danzi:** nationality, professions, life dates, present-day reputation, specific work, fourth-movement marking and five instruments are all independently supported. Nothing asserts holiday composition.
- **Soni Ventorum:** historical residency, official Puerto Rican formation, archive, exact track attribution and its stated Commons licence checked. The only correction distinguishes official formation from earlier quintets.

## Guest-honesty results

**PASS.** Checked all host introductions, all guest turns and both public variants against `cast.json` and the brief.

| Check | Result |
| --- | --- |
| Exact disclosure in A0 home | PASS: immediately after “Good afternoon, friends.” |
| Exact disclosure in A0 public | PASS: immediately after the same greeting. |
| Exact disclosure in B0 | PASS: immediately after “And good afternoon from me.” |
| Anouk Barriere | Fictional violist and music historian from Lyon, matching the cast. No named employer or real ensemble affiliation. |
| Katrin Wellenhorst | Fictional Hamburg musicologist studying Brahms, matching the cast. No named employer or real ensemble affiliation. |
| Peggy Aldercombe | Fictional retired orchestral violinist on Salt Spring Island who plays quartets with neighbours; second-violin history matches the cast. No named employer or real ensemble affiliation. |
| Living real people as friends, teachers or colleagues | None. No such relationships are attributed to a guest. |
| Implication that a guest is a real interviewee | None beyond the disclosed dramatic interview format. All three are explicitly identified as written characters at both hour openings. |
| Real ensembles and university names | Soni Ventorum and the University of Washington are discussed as historical subjects and recording credits, never as fictional guests' employers. |

Exact disclosure, present unchanged in all three required spoken fields:

> Our guests are characters written for the programme, voiced, like your hosts, by speech synthesis, and everything they tell you about the music has been checked.

## Edits

One affected sentence replaced by two short sentences in BSeattle; no other script changes.

**Old:** “The group formed in Puerto Rico in the early nineteen sixties, and the University of Washington brought it to Seattle as its resident quintet in nineteen sixty-eight.”

**New:** “The group took its official form in Puerto Rico in the early nineteen sixties. The University of Washington made it its resident quintet in nineteen sixty-eight.”

**Reason:** the primary history describes earlier high-school and Seventh Army quintets. Specify the Puerto Rican official formation without erasing them; preserve the verified 1968 residency. The replacement sentences have fifteen and fourteen words, respectively, and use speech-compatible ASCII.

No edits to the already cautious Goldberg anecdote or Schubert sonata attribution: each already clearly communicates the unresolved evidence. No changes to identifiers, plan entries, titles, music, humour, opinions or private dedication.

## Sources

[rpm]: https://www.worldradiohistory.com/CANADA/RPM/70s/1973/RPM-1973-11-03.pdf
[kerr]: https://www.cbc.ca/news/canada/cbc-mourns-passing-of-pioneer-bob-kerr-1.367320
[haydn]: https://www.henle.de/media/b9/f6/c8/1690886054/0212-1690886054-sync.pdf
[recordings]: https://archive.org/metadata/MusopenCollectionAsFlac
[collection]: https://archive.org/details/MusopenCollectionAsFlac
[letter]: https://artandmusic.yale.edu/romantic-landscapes/mendelssohn-scotland/mendelssohn-gallery2-letter-his-family
[staffa]: https://mendelssohninscotland.com/islands-staffa-and-iona
[musopen]: https://blog.okfn.org/2010/11/05/how-we-crowdfunded-70k-to-make-public-domain-recordings-of-public-domain-works/
[spillville]: https://www.antonin-dvorak.cz/en/life/places/spillville/
[american]: https://www.antonin-dvorak.cz/en/work/string-quartet-no-12-in-f-major/
[first]: https://www.laphil.com/works/symphony-no-1-brahms
[brahms-edition]: https://api.pageplace.de/preview/DT0400.9783795713690_A29754251/preview-9783795713690_A29754251.pdf
[brahms-second]: https://www.bso.org/works/brahms-symphony-no-2
[goldberg]: https://www.berliner-philharmoniker.de/en/stories/the-mysteries-of-the-goldberg-variations/
[gould]: https://www.glenngould.ca/2017/06/27/glenn-gould-the-goldberg-variations/
[katz]: https://shelleykatz.com/goldberg-variations-1997/
[grieg]: https://api.pageplace.de/preview/DT0400.9783795721169_A29749157/preview-9783795721169_A29749157.pdf
[ibsen]: https://en.wikisource.org/wiki/The_Collected_Works_of_Henrik_Ibsen/Volume_4
[schubert]: https://www.henle.de/media/a8/0c/c3/1762863843/1559.pdf
[vogl]: https://oeml.acdh-dev.oeaw.ac.at/musik_V/Vogl_Johann_Michael.html
[eight]: https://www.schubertsong.uk/text/namentagslied/
[borodin]: https://www.chambermusicsociety.org/about-the-music/compositions/borodin-string-quartet-2
[science]: https://scindeks-clanci.ceon.rs/data/pdf/0042-8450/2013/0042-84501302233I.pdf
[soni-history]: https://soniventorum.com/soniventorum_history.html
[soni-archive]: https://soniventorum.com/soniventorum_archives.html
[danzi-recording]: https://commons.wikimedia.org/wiki/File:Franz_Danzi_-_Wind_Quintet_Op._67_No._2_in_E_minor_-_4._Allegretto.ogg
[danzi-score]: https://www.idrs.org/scores/Lehrer2/Danzi/Music/DZOp67No2.html
[danzi-bio]: https://polskabibliotekamuzyczna.pl/encyklopedia/danzi/?lang=en
[danzi-reputation]: https://sofiaphilharmonic.com/en/artists/franz-danzi-en/
[smetana]: https://www.bso.org/works/smetana-vysehrad-moldau-ma-vlast
[river]: https://www.njsymphony.org/assets/doc/1920-S5-Winter-Festival-Prokofievs-Romeo-and-Juliet-online-extended-notes-174222582b.pdf
[suk]: https://www.antonin-dvorak.cz/en/index-of-names/suk-josef-1874-1935/
[meditation]: https://geraldlarner.com/work/schubert-programme-meditation-on-the-old-czech-hymn-st-wenceslas-op-35
[disc-drive]: https://www.cbc.ca/radio/rewind/jurgen-gothe-cbc-host-music-cat-and-wine-lover-1.3060243
