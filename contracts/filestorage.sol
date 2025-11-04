// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

contract FileStorage {
    struct File {
        uint256 id;
        string fileName;
        string fileHash;
        string fileType;
        uint256 uploadTime;
        address uploader;
    }

    uint256 public fileCount = 0;
    mapping(uint256 => File) public files;

    event FileUploaded(
        uint256 indexed id,
        string fileName,
        string fileHash,
        string fileType,
        uint256 uploadTime,
        address indexed uploader
    );

    function uploadFile(
        string memory _fileName,
        string memory _fileHash,
        string memory _fileType
    ) public {
        require(bytes(_fileHash).length > 0, "File hash is required");
        require(bytes(_fileName).length > 0, "File name is required");

        fileCount++;
        files[fileCount] = File(
            fileCount,
            _fileName,
            _fileHash,
            _fileType,
            block.timestamp,
            msg.sender
        );

        emit FileUploaded(
            fileCount,
            _fileName,
            _fileHash,
            _fileType,
            block.timestamp,
            msg.sender
        );
    }

    function getFile(uint256 _id) public view returns (File memory) {
        require(_id > 0 && _id <= fileCount, "Invalid file ID");
        return files[_id];
    }

    function getAllFiles() public view returns (File[] memory) {
        File[] memory allFiles = new File[](fileCount);
        for (uint256 i = 1; i <= fileCount; i++) {
            allFiles[i - 1] = files[i];
        }
        return allFiles;
    }
}
