from social_agent.captions import build_ass, group_words
from social_agent.transcript import Transcript, Segment, Word, parse_ts, fmt_ts


def words(*items):
    return [Word(t, s, e) for t, s, e in items]


def test_group_breaks_on_count_pause_and_sentence_end():
    ws = words(("one", 0, .2), ("two", .2, .4), ("three", .4, .6), ("four", .6, .8),
               ("end.", .8, 1.0), ("after", 1.05, 1.2), ("pause", 3.0, 3.2))
    cues = [c.words for c in group_words(ws, max_words=3)]
    assert cues == [["one", "two", "three"], ["four", "end."], ["after"], ["pause"]]


def test_short_gaps_are_bridged():
    cues = group_words(words(("a.", 0, .5), ("b", .7, 1.0)))
    assert cues[0].end == cues[1].start == .7


def test_ass_offsets_times_and_escapes_braces():
    ass = build_ass(words(("{hi}", 10.0, 10.5)), offset=9.0, width=1080, height=1920)
    line = [l for l in ass.splitlines() if l.startswith("Dialogue")][0]
    assert "0:00:01.00,0:00:01.50" in line
    assert "(HI)" in line and "{hi}" not in line


def test_words_between_and_roundtrip(tmp_path):
    t = Transcript("v.mp4", "en", [Segment(0, 2, " hi there", words(("hi", 0, .5), ("there", 1.5, 2)))])
    assert [w.text for w in t.words_between(1, 3)] == ["there"]
    t.save(tmp_path / "t.json")
    assert Transcript.load(tmp_path / "t.json") == t
    assert t.to_outline() == "[00:00.00 - 00:02.00] hi there"


def test_timestamps():
    assert parse_ts("1:23.5") == 83.5 and parse_ts("0:01:00") == 60 and parse_ts(7) == 7.0
    assert fmt_ts(3725.5) == "1:02:05.50"
