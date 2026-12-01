import pytest

from tools.build import patch_table
from tools.check import problems
from tools.common import Entry, TsvRow, decode_cell, encode_cell, game_parse, join_entries, live_entries, text_hash

TABLE = "\r\n".join(
    [
        "Text ID\tEnglish\tGerman\tFrench",
        "OVERRIDE=Gulag\t\t",
        '&Text.A\t"Right, listen up!"\t"Aufgepasst!"\tx',
        "&Text.A\tSecond variant\tZweite\tx",
        "Text.Empty\t\t\t",
        'Text.Quote\tSay ""hi""\tSag ""hallo""\tx',
        "Text.Short\tOK",
        "END\t\t",
        "Text.AfterEnd\tIgnored\tIgnoriert\t",
    ]
)


def test_decode_matches_game_quote_rules():
    assert decode_cell('"Right, listen up!"') == "Right, listen up!"
    assert decode_cell('Say ""hi""') == 'Say "hi"'
    assert decode_cell('""') == '""'  # cells of length <= 2 are left alone
    assert decode_cell("a b") == "a b"


@pytest.mark.parametrize("text", ['Dedi ki "selam"', "Düz metin", "Satır\\nİki", "OK", '"tırnaklı"'])
def test_encode_round_trips_through_game_parser(text):
    assert decode_cell(encode_cell(text)) == text


def test_encode_rejects_unrepresentable():
    with pytest.raises(ValueError):
        encode_cell('"')
    with pytest.raises(ValueError):
        encode_cell("a\tb")


def test_live_entries_follow_loader_rules():
    entries = live_entries(TABLE)
    assert [(e.row, e.id, e.en) for e in entries] == [
        (2, "&Text.A", "Right, listen up!"),
        (3, "&Text.A", "Second variant"),
        (5, "Text.Quote", 'Say "hi"'),
        (6, "Text.Short", "OK"),
    ]


def test_patch_writes_target_column_and_falls_back_to_english():
    entries = live_entries(TABLE)
    entries[0].tr = 'Pekâlâ, "dinleyin"!'
    entries[3].tr = "Tamam"
    rows = game_parse(patch_table(TABLE, entries))
    assert rows[2][2] == 'Pekâlâ, "dinleyin"!'
    assert rows[3][2] == "Second variant"  # untranslated -> English, never German
    assert rows[6][2] == "Tamam"  # short row gets padded
    assert rows[2][3] == "x"  # other languages untouched
    assert rows[8][2] == "Ignoriert"  # rows after END are not touched


def test_patch_rejects_stale_rows():
    entries = live_entries(TABLE)
    entries[0].en = "changed"
    with pytest.raises(ValueError):
        patch_table(TABLE, entries)


def test_join_matches_by_row_id_and_english_hash():
    source = live_entries(TABLE)
    rows = [
        TsvRow(2, "&Text.A", text_hash("Right, listen up!"), "Pekâlâ, dinleyin!"),
        TsvRow(5, "Text.Quote", text_hash("old English"), "Eski"),  # English changed
        TsvRow(6, "Text.Short", text_hash("OK"), ""),
    ]
    entries, stale = join_entries(source, rows)
    assert [(e.row, e.tr) for e in entries] == [(2, "Pekâlâ, dinleyin!"), (3, ""), (5, ""), (6, "")]
    assert [r.row for r in stale] == [5]


def test_join_follows_rows_that_moved_in_another_build():
    source = live_entries(TABLE)
    moved = TsvRow(9, "Text.Short", text_hash("OK"), "Tamam")
    ambiguous = TsvRow(9, "&Text.X", text_hash("Second variant"), "İkinci")  # wrong id
    entries, stale = join_entries(source, [moved, ambiguous])
    assert {e.row: e.tr for e in entries}[6] == "Tamam"
    assert stale == [ambiguous]


def _errors(en, tr):
    return problems(Entry(1, "Text.X", en, tr))[0]


def test_check_placeholders_and_markup():
    assert _errors("Find $ItemToGet", "$ItemToGet eşyasını bul") == []
    assert _errors("Find $ItemToGet", "Eşyayı bul") != []
    assert _errors("Find $ItemToGet", "$ItemToGetı bul") != []  # glued Turkish letter
    assert _errors("Find $ItemToGet", "$ItemToGetin yeri") != []  # glued ASCII letter
    assert _errors("Find $ItemToGet", "$ItemToGet'ı bul") != []  # suffix can't follow harmony
    assert _errors("Hi $name!", "Selam $name!") == []
    assert _errors("'$name'", "'$name'") == []
    assert _errors("Press [IN=UI_Submit]", "[IN=UI_Submit] tuşuna bas") == []
    assert _errors("Press [IN=UI_Submit]", "Onayla") != []
    assert _errors("<color=#fff>Hi</color>", "<color=#fff>Selam</color>") == []
    assert _errors("<color=#fff>Hi</color>", "Selam") != []
    assert _errors("Hello", "Merhaba buradan") == []
    assert _errors("Hello", "Merhaba burادan") != []  # stray Arabic letter


def _game_font_bytes():
    import UnityPy

    from tools.common import ORIGINAL_ASSETS

    if not ORIGINAL_ASSETS.exists():
        pytest.skip("original game assets not extracted")
    env = UnityPy.load(str(ORIGINAL_ASSETS))
    for obj in env.objects:
        if obj.type.name == "Font":
            data = obj.read()
            if data.m_Name == "EscapistsMobileFont_2016" and len(data.m_FontData):
                return bytes(data.m_FontData)
    pytest.fail("game font not found")


def test_dotless_i_becomes_i_without_dot():
    import io

    from fontTools.pens.recordingPen import RecordingPen
    from fontTools.ttLib import TTFont

    from tools.fontfix import fix_dotless_i

    font = TTFont(io.BytesIO(fix_dotless_i(_game_font_bytes())))
    cmap, glyphs = font.getBestCmap(), font.getGlyphSet()

    def outline(ch):
        pen = RecordingPen()
        glyphs[cmap[ord(ch)]].draw(pen)
        return pen.value

    i_ops, dotless_ops = outline("i"), outline("ı")
    assert dotless_ops == i_ops[: len(dotless_ops)]  # the stem contour of "i"
    assert len(dotless_ops) < len(i_ops)  # without the dot
    assert font["hmtx"][cmap[ord("ı")]] == font["hmtx"][cmap[ord("i")]]
