from InquirerPy import inquirer
from InquirerPy.base.control import Choice
from pathlib import Path
import mp3
import os
import random


def main():
    # will get folder dir from rust func
    music_folder_dir = mp3.get_music_dir()
    print(music_folder_dir)

    # will then look through the dir and list out the folders, then the files in them
    # can play WAV, MP3, FLAC, OGG (Vorbis), AAC, QOA, mp4 it seemes
    # converts to path
    music_path = Path(music_folder_dir)
    music_menu(music_path, music_path)


def music_menu(folder_path, root_path):
    # Main loop for the music menu navigation
    playlist = []
    # Supported audio file extensions by rodio (excluding mp4)
    allowed_extensions = [".wav", ".mp3", ".flac", ".ogg", ".aac", ".qoa"]

    while True:
        # Get all items (files and folders) in the current folder
        items = list(folder_path.iterdir())
        # Initialize the list of choices for the inquirer select
        choices = []
        # Check if the current folder is not the root music folder to add back option
        if folder_path != root_path:
            # Add the back option to go to parent folder
            choices.append(Choice("back", "⬅️ Go back to parent folder"))
        # Add shuffle option if there are playable files
        if any(
            item.is_file() and item.suffix.lower() in allowed_extensions
            for item in items
        ):
            choices.append(Choice("shuffle", "🔀 Shuffle"))
        # Loop through each item in the folder
        for item in items:
            # Check if the item is a directory
            if item.is_dir():
                # Add folder choice with folder icon
                choices.append(Choice(item, f"📁 {item.name}"))
            elif item.is_file() and item.suffix.lower() in allowed_extensions:
                # Add file choice with music note icon only for supported formats
                choices.append(Choice(item, f"🎵 {item.name}"))
        # Add quit option at the end
        choices.append(Choice("quit", "Quit"))

        # Display the selection menu with current folder name
        selected = inquirer.select(
            message=f"Select in {folder_path.name}:", choices=choices
        ).execute()

        # If quit is selected, break the loop
        if selected == "quit":
            break
        # If back is selected, return to go back to parent
        elif selected == "back":
            return  # go back to parent
        elif selected == "shuffle":
            # Shuffle all playable files in the current directory and play them
            files = [
                str(item)
                for item in items
                if item.is_file() and item.suffix.lower() in allowed_extensions
            ]
            random.shuffle(files)
            mp3.play_mp3(files)
            print("Playing shuffled playlist")
        # If selected item is a directory, recurse into it
        elif selected.is_dir():
            music_menu(selected, root_path)  # navigate into folder
        else:
            # Find the index of the selected file in the items list
            file_index = items.index(selected)
            # Append the selected file and all subsequent playable files to the playlist
            for i in range(file_index, len(items)):
                if items[i].is_file() and items[i].suffix.lower() in allowed_extensions:
                    playlist.append(str(items[i]))
            # Play the playlist starting from the selected song
            mp3.play_mp3(playlist)
            print(f"Playing from {selected.name} onwards")


main()
