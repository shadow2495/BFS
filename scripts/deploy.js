const hre = require("hardhat");
require('dotenv').config();


async function main() {
const FileStorage = await hre.ethers.deployContract("FileStorage");
await FileStorage.waitForDeployment();


console.log("FileStorage deployed to:", await FileStorage.getAddress());
}


main().catch((error) => {
console.error(error);
process.exitCode = 1;
});