use notes::Notes;

#[test]
#[ignore]
fn the_last_title_is_the_newest_note() {
    let mut notes = Notes::default();
    assert_eq!(notes.last_title(), None);
    notes.add("write the report").unwrap();
    notes.add("send it").unwrap();
    assert_eq!(notes.last_title(), Some("send it"));
}
