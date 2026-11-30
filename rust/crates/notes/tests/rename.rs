use notes::{Error, Notes};

#[test]
#[ignore]
fn a_note_gets_its_new_title_trimmed() {
    let mut notes = Notes::default();
    notes.add("write the report").unwrap();
    assert_eq!(notes.rename(1, "  send the report "), Ok(()));
    assert_eq!(notes.all()[0].title, "send the report");
}

#[test]
#[ignore]
fn an_empty_title_is_refused() {
    let mut notes = Notes::default();
    notes.add("write the report").unwrap();
    assert_eq!(notes.rename(1, "   "), Err(Error::NoTitle));
}

#[test]
#[ignore]
fn there_is_no_note_zero_or_past_the_end() {
    let mut notes = Notes::default();
    notes.add("write the report").unwrap();
    assert_eq!(notes.rename(0, "send it"), Err(Error::NoSuchNote(0)));
    assert_eq!(notes.rename(2, "send it"), Err(Error::NoSuchNote(2)));
}
