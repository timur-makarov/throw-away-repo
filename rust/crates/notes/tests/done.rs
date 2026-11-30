use notes::Notes;

#[test]
#[ignore]
fn a_finished_note_is_counted() {
    let mut notes = Notes::default();
    notes.add("write the report").unwrap();
    notes.add("send it").unwrap();
    notes.finish(2).unwrap();
    assert_eq!(notes.done_count(), 1);
}
