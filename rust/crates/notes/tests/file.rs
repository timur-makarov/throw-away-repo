use notes::{Error, Notes};

#[test]
#[ignore]
fn what_is_rendered_parses_back_to_the_same_notes() {
    let mut notes = Notes::default();
    notes.add("write the report").unwrap();
    notes.add("send [it]").unwrap();
    notes.finish(2).unwrap();
    assert_eq!(Notes::parse(&notes.render()), Ok(notes));
}

#[test]
#[ignore]
fn a_line_that_is_not_a_note_is_named() {
    assert_eq!(Notes::parse("[ ] one\nsend it\n"), Err(Error::BadLine(2)));
}

#[test]
#[ignore]
fn a_file_that_is_not_there_holds_no_notes() {
    let path = std::env::temp_dir().join(format!("notes-missing-{}", std::process::id()));
    assert!(Notes::load(&path).unwrap().all().is_empty());
}

#[test]
#[ignore]
fn notes_saved_load_back_the_same() {
    let path = std::env::temp_dir().join(format!("notes-saved-{}", std::process::id()));
    let mut notes = Notes::default();
    notes.add("write the report").unwrap();
    notes.finish(1).unwrap();
    notes.save(&path).unwrap();
    assert_eq!(Notes::load(&path).unwrap(), notes);
    std::fs::remove_file(&path).unwrap();
}

#[test]
#[ignore]
fn a_folder_is_no_file_of_notes() {
    assert!(Notes::load(&std::env::temp_dir()).is_err());
}

#[test]
#[ignore]
fn each_error_says_what_is_wrong() {
    assert_eq!(Error::NoTitle.to_string(), "a note needs a title");
    assert_eq!(Error::NoSuchNote(4).to_string(), "there is no note 4");
    assert_eq!(Error::BadLine(2).to_string(), "line 2 is not a note");
}
