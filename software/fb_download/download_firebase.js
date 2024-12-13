const admin = require("firebase-admin");
const JSZip = require("jszip");
const fs = require("fs");

// Initialize Firebase Admin SDK
const serviceAccount = require("./wifi-kill-9003f-firebase-adminsdk-zyylo-b311504009.json");

admin.initializeApp({
  credential: admin.credential.cert(serviceAccount),
  storageBucket: "wifi-kill-9003f.appspot.com", // Replace with your bucket name
});

// Reference to your storage bucket
const bucket = admin.storage().bucket();

const downloadFolderAsZip = async () => {
  try {
      const jszip = new JSZip();

      // List all files in the '1204' folder
      const [files] = await bucket.getFiles({ prefix: "1204/" });

      console.log(`Found ${files.length} files in the '1204' folder.`);

      // Fetch each file and add it to the ZIP
      const filePromises = files.map(async (file) => {
          const [fileData] = await file.download(); // Download the file content
          const fileName = file.name.replace("1204/", ""); // Remove folder prefix from name
          jszip.file(fileName, fileData); // Add file to the ZIP
      });

      await Promise.all(filePromises); // Wait for all files to be added to the ZIP

      // Generate ZIP file
      const zipContent = await jszip.generateAsync({ type: "nodebuffer" });

      // Save ZIP locally
      fs.writeFileSync("1204-folder.zip", zipContent);

      console.log("ZIP file created successfully: 1204-folder.zip");
  } catch (error) {
      console.error("Error downloading and zipping folder:", error);
  }
};

// Execute the function
downloadFolderAsZip();