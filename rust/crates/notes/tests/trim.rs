use notes::{Error, Notes};

#[test]
#[ignore]
fn the_spaces_around_a_title_are_dropped() {
    let mut notes = Notes::default();
    notes.add("  write the report ").unwrap();
    assert_eq!(notes.all()[0].title, "write the report");
}

#[test]
#[ignore]
fn a_title_of_only_spaces_is_refused() {
    assert_eq!(Notes::default().add("   "), Err(Error::NoTitle));
}
