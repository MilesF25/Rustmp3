use pyo3::prelude::*;

/// A Python module implemented in Rust.
#[pymodule]
mod mp3 {

    use device_query::{DeviceQuery, DeviceState, Keycode};
    use directories::UserDirs;
    use pyo3::prelude::*;

    use rodio::{Decoder, OutputStream, Sink};
    use std::fs::File;
    use std::io;
    use std::io::BufReader;

    use std::thread;
    use std::time::Duration;

    #[pyfunction]

    fn get_music_dir() -> Option<String> {
        //assuming it is windows
        // userdir is to get the User directory, if something is there then
        if let Some(user_dirs) = UserDirs::new() {
            // This uses the Windows "Known Folder" API (FOLDERID_Music)

            //gets the music directory
            if let Some(music_path) = user_dirs.audio_dir() {
                println!("Your music is here: {:?}", music_path);
                Some(music_path.to_string_lossy().to_string())
            } else {
                println!("Could not find a music folder on this system.");
                None
            }
        } else {
            println!("Could not find music directory, please enter it");
            let mut music_dir = String::new();

            io::stdin()
                .read_line(&mut music_dir)
                .expect("Failed to read line");

            let music_dir = music_dir.trim().replace('"', "").to_string();
            Some(music_dir)
        }
    }
    #[pyfunction]

    fn play_mp3(music_path: Vec<String>) {
        let (_stream, stream_handle) = OutputStream::try_default().unwrap();
        let sink = Sink::try_new(&stream_handle).unwrap();
        let device_state = DeviceState::new();

        for songfile in music_path {
            let file = File::open(&songfile).expect("File not found");
            let source = Decoder::new(BufReader::new(file)).unwrap();

            sink.append(source);
            println!("Playing: {}", songfile);

            // Control Loop
            while !sink.empty() {
                let keys = device_state.get_keys();

                //check to see if key is being picked up
                // if !keys.is_empty() {
                //     println!("Currently pressed keys: {:?}", keys);
                // }

                // PRESS 'F10' TO SKIP
                if keys.contains(&Keycode::F11) {
                    println!("Skipping track...");
                    sink.stop();
                }
                if keys.contains(&Keycode::F10) {
                    if sink.is_paused() {
                        sink.play();
                    } else {
                        sink.pause();
                    }
                    // Debounce: wait so it doesn't flicker between play/pause
                    thread::sleep(Duration::from_millis(300));
                }

                // PRESS 'Delete TO QUIT
                if keys.contains(&Keycode::Delete) {
                    return;
                }

                thread::sleep(Duration::from_millis(10));
            }
        }
