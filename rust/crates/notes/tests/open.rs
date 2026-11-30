use notes::Notes;

#[test]
#[ignore]
fn the_first_open_note_is_found() {
    let mut notes = Notes::default();
    assert_eq!(notes.first_open(), None);
    notes.add("write the report").unwrap();
    notes.add("send it").unwrap();
    assert_eq!(notes.first_open(), Some(1));
    notes.finish(2).unwrap();
    let count = notes.count();
    assert_eq!((count.done, count.open), (1, 1));
}

#[test]
#[ignore]
fn a_title_is_read_by_its_number() {
    let mut notes = Notes::default();
    notes.add("write the report").unwrap();
    assert_eq!(notes.title(1), Ok("write the report"));
    assert!(notes.title(2).is_err());
}
