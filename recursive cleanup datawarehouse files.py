''' 
Purpose: 
It cleans up the prod DWH path by reading "cleanup_files.yaml" for configurations, 
then it will zip the old files and move to an archive directory with naming containing "cleanup_archive"

Python verion: 3.7.5 (MS recommended version)

Source code:
This cleanup_dwh_files.py file
cleanup_files.yaml

To run: depends on python commands in your environment

if not providing any arguments, the program will process the cleanup_files.yaml
python cleanup_dwh_files.py
python3 cleanup_dwh_files.py

Or with argument, the program will only process the argument directories, not the directories in yaml file.
But the archive_location still gets read from the cleanup_files.yaml. 
Sample command:
python3 cleanup_dwh_files.py /home/hehe/cleanup_files/command_directory 300
or
python3 cleanup_dwh_files.py /home/hehe/cleanup_files/command_directory


Author: Rocky Wang
Date: 9/2022
'''

import os,sys
from sqlite3 import Timestamp
import yaml  #pip3 install pyyaml
from pathlib import Path
from time import ctime
import datetime as dt
import zlib
from zipfile import ZIP_DEFLATED, ZipFile
import argparse

'''
Recursively zip old files, then move to archive location, then delete original files
All the archived files' directories are removed, so they can all be stored under the archive_folder directory
 
All the archived files have timestamps in the filenames, so files won't overwrite each other 
even if same filenames were stored in different folders

Also, the timestamps will be easier to track when the files are archived

After a file is moved to zip folder, it is immediately delelted without waiting all files gets zipped to save space

 e.g. /mnt/c/Users/pywan/OneDrive/rwcode/cleanup_files/archive_folder/
'''
def rmtree(f:Path,remove_before,archive_location:Path):   
    if f.is_file():
        #print(f.parents[0]) #upper directory name  
        #print(f)
        #print(remove_before)
        #print(dt.datetime.fromtimestamp(f.stat().st_mtime))
        #print ('*' * 9 )

        if remove_before.timestamp() > f.stat().st_mtime: #for older files
            #print(str(f).find(".zip"))
            #be careful, xlsx extension is actually a valid zip file with is_zipfile(f)
            if str(f).find(".zip") == -1: # if can't find, it means it is not a zipped file
                #zip it, then move it
                zipfilename= str(f)+".zip"
                with ZipFile(zipfilename, mode ="w",compression=ZIP_DEFLATED,compresslevel=9) as archive:
                    archive.write(str(f))
                
                    #move zip files to the archive location
                    #print(zipfilename)
                    #print(f.name)

                    newmovedfilename=str(archive_location)+"/"+Path(zipfilename).name+str(dt.datetime.now())
                    #print(newmovedfilename)
                    Path(zipfilename).rename(newmovedfilename) #the new zip file has a new current timestamp
                    

            #delete the original file, either non-zip file or zip file
            f.unlink()
    elif f.is_dir():
        for child in f.iterdir():
            rmtree(child,remove_before,archive_location)
        #if(file is not None):
        #print (file)
    else:
        print("It is not a valid directory")
        exit(0)


def init_argparse() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        usage="%(prog)s [OPTION] [FILE]...",
        description="To cleanup appointed directory.",
    )
    parser.add_argument(
        "-v", "--version", action="version",
        version=f"{parser.prog} version 1.0.0"
    )
    parser.add_argument("files", nargs="*")
    return parser

def loop_config(config,archive_location):
    #Loop the directories in the yaml file
    for key,value in config.items():
        if type(value) not in [int]:
            raise TypeError("Must be int")
        if value < 0:
            raise ValueError("Must be positive")

        #print(key)
        removeme=Path(key)
        #print (removeme)
        removeme.mkdir(parents=True, exist_ok=True)

        remove_before=dt.datetime.now()-dt.timedelta(seconds=value)
        #print (remove_before)

        rmtree(removeme,remove_before,archive_location)
    print("Successfully looped directories in yaml!")    


def main():

    # read yaml file
    print(Path().absolute())
    filename="./cleanup_files.yaml"
 
    try:
        with open(filename,"r") as f:
            config=yaml.safe_load(f)
    except FileNotFoundError:
        print("File not found. Check the path variable and filename")
        exit()

    #Find the Archive location, e.g. /mnt/c/Users/pywan/OneDrive/rwcode/cleanup_files/archive_folder/
    for key,value in config.items():
        if key.find("archive_folder") > 0:
            archive_location = Path(key)
            break
        print("Please provide an archive path with naming \'archive_folder\' in the yaml file")
        exit(0)

    #python3 cleanup_dwh_files.py /mnt/c/Users/pywan/OneDrive/rwcode/cleanup_files/command_directory
    parser = init_argparse()
    args = parser.parse_args()
    #print(args.files)

    if not args.files: #Loop the directories in the yaml file
        loop_config(config,archive_location)
        #print(config)
        #print (config[0])
    else: # if there is at least an argument
        if (len(args.files)==1): #means no time parameter is provided, so use default value 0--archive all
            #print(args.files[0])
            value=0
        elif (len(args.files)==2): #means a time parameter is provided
            #print(args.files[0])
            #print(args.files[1])
            value=int(args.files[1])
            if value < 0:
                raise ValueError("Must be positive")
        else:
            print ("Only accept 1 argument for directory name or 2 arguments for directory name and time")
            exit(0)

        #print(key)
        removeme=Path(args.files[0])
        print (removeme)

        remove_before=dt.datetime.now()-dt.timedelta(seconds=value)
        #print (remove_before)

        rmtree(removeme,remove_before,archive_location)
        print("Successfully archived the directory!")   

if __name__ == "__main__":
    main()