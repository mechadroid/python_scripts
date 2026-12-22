from pathlib import Path
import shutil
import argparse

def batch_rename(source_dir, source_pattern, destination_dir):
    
    source = Path(source_dir)
    destination = Path(destination_dir)
    is_civil = False

    if not source.is_dir():
        print(f"Error: Source directory not found: {source}")
        return
    
    files = sorted(source.glob(source_pattern))

    if not files:
        print("No matching files found.")
        return
    
    for file in files:

        filename = file.stem

        try:
            if all(char.isdigit() or char == "_" for char in filename):
               is_civil= True 
               group = "CIVIL"
               remaining = filename
            else:               
               group, remaining = filename.split("-",1)
               group = group.upper()
            
            file_id = remaining 
            description = ""
            
            if "_" in remaining:
               file_id, description = remaining.split("_",1)   
                            
            if not group or not file_id:
                raise ValueError("Empty filename component")
                
        except ValueError:
            print(f"Invalid filename: {file.name}")
            continue

        target_dir = destination / group
        target_dir.mkdir(parents=True, exist_ok=True)

        file_id_prefix = {
            "CIVIL": "SNEI-AMRL-CIV-F",
            "STR": "SNEI-AMRL-STR-F",
            "ELEC":"SNEI-AMRL-ELEC-F",
            "WFSP": "RFI-W-F-SP",
            "CNX": "RFI-CNX-FRP",
            "MFTK": "RFI-M-F-TK",
            "WFPI": "RFI-W-F-PI",
            "WFSP": "RFI-W-F-SP",
            "WFTK": "RFI-W-F-TK",
            "WSPI": "RFI-W-S-PI",
            "MFLR": "RFI-M-F-FLR",
            "WFLR": "RFI-W-F-FLR",
            "NCF":  "RFI-NC-F",
            "QOR":  "SBTK-ASP-SNEI-QOR",
            "ROT": "RFI-M-F-ROT",
            "PF":"RFI-P-F",
            "FG":"RFI-CNX-FG",
            "FRP":"RFI-P-FRP",
            "HVAC":"RFI-HVAC",
            "INST":"RFI-INST-F",
            "MFSP":"RFI-M-F-SP",
            "MFST":"RFI-M-F-ST",
            "PASPI":"RFI-PA-S-PI",
            "PFF":"RFI-P-FF",
            "PS":"RFI-P-S",
            "WSPI":"RFI-W-S-PI",
        }

        prefix = file_id_prefix.get(group, group)

        new_file = target_dir / f"{prefix}-{file_id}{file.suffix}"

        if new_file.exists():
            vers = 1

            while True:
                file_vers = new_file.with_name(f"{new_file.stem}_v{vers:02d}{new_file.suffix}")

                if not file_vers.exists():
                    break

                vers += 1
            shutil.move(str(new_file),str(file_vers))       

        shutil.move(str(file),str(new_file))

        print(f"Moved: {file.name} -> {new_file} " )


    print("\nProcessing completed.")


def main():

    parser = argparse.ArgumentParser(
        description="Batch rename and organize files by group and ID."
    )

    parser.add_argument(
        "source_dir",
        help="Source directory containing the files"
    )

    parser.add_argument(
        "source_pattern",
        help="File pattern to match (e.g. *.pdf)"
    )

    parser.add_argument(
        "destination_dir",
        help="Destination directory"
    )

    args = parser.parse_args()

    batch_rename(
        args.source_dir,
        args.source_pattern,
        args.destination_dir
    )


if __name__ == "__main__":
    main()