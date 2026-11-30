use notes::Notes;

#[test]
fn each_note_follows_its_number() {
    let mut notes = Notes::default();
    notes.add("write the report").unwrap();
    notes.add("send it").unwrap();
    assert_eq!(notes.numbered(), "1. write the report\n2. send it\n");
}
