const { expect } = require("chai");
const { ethers } = require("hardhat");


describe("FileStorage", function () {
let FileStorage, fileStorage, owner, addr1;


beforeEach(async function () {
FileStorage = await ethers.getContractFactory("FileStorage");
[owner, addr1] = await ethers.getSigners();
fileStorage = await FileStorage.deploy();
await fileStorage.waitForDeployment();
});


it("should upload and fetch file metadata", async function () {
await fileStorage.connect(addr1).uploadFile("example.txt", "QmHashExample", "txt");
const files = await fileStorage.getAllFiles();
expect(files.length).to.equal(1);
expect(files[0].fileName).to.equal("example.txt");
expect(files[0].fileHash).to.equal("QmHashExample");
expect(files[0].uploader).to.equal(addr1.address);
});
});