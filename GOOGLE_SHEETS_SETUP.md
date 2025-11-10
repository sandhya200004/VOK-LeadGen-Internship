# Google Sheets Export Setup Guide

## Overview

The Triverse Solutions LeadGen platform now supports **direct export to Google Sheets**! Instead of downloading CSV files to your computer, you can export leads directly to Google Drive where they automatically open as editable spreadsheets.

## Benefits

✅ **No Downloads Required** - Leads export directly to Google Drive  
✅ **Instant Collaboration** - Share sheets with team members immediately  
✅ **Auto-Formatting** - Headers are styled, columns auto-sized  
✅ **Cloud Storage** - All exports saved in one place  
✅ **Real-time Access** - Open from anywhere with internet  

---

## Setup Instructions

### Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"Create Project"** or select an existing project
3. Give your project a name (e.g., "Triverse LeadGen Export")
4. Click **"Create"**

### Step 2: Enable Required APIs

1. In your Google Cloud project, go to **"APIs & Services" → "Library"**
2. Search for and enable the following APIs:
   - **Google Sheets API** - Click "Enable"
   - **Google Drive API** - Click "Enable"

### Step 3: Create a Service Account

1. Go to **"APIs & Services" → "Credentials"**
2. Click **"Create Credentials" → "Service Account"**
3. Fill in the details:
   - **Service account name**: `leadgen-exporter` (or any name)
   - **Service account ID**: Will auto-generate
   - **Description**: "Service account for exporting leads to Google Sheets"
4. Click **"Create and Continue"**
5. **Grant roles** (Optional but recommended):
   - Select **"Basic" → "Editor"** role
6. Click **"Continue"** then **"Done"**

### Step 4: Generate Service Account Key

1. In **"Credentials"**, find your newly created service account
2. Click on the service account email
3. Go to the **"Keys"** tab
4. Click **"Add Key" → "Create new key"**
5. Select **"JSON"** format
6. Click **"Create"**
7. A JSON file will download - **Keep this file secure!**

### Step 5: Configure the Application

1. Open the downloaded JSON file in a text editor
2. **Copy the entire contents** (it should look like this):

```json
{
  "type": "service_account",
  "project_id": "your-project-id",
  "private_key_id": "...",
  "private_key": "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----\n",
  "client_email": "leadgen-exporter@your-project.iam.gserviceaccount.com",
  "client_id": "...",
  "auth_uri": "https://accounts.google.com/o/oauth2/auth",
  "token_uri": "https://oauth2.googleapis.com/token",
  ...
}
```

3. Open your `.env` file in the project root
4. Find the line `GOOGLE_CREDENTIALS_JSON=`
5. **Paste the entire JSON content on a single line** (remove all line breaks)

**Example:**
```env
GOOGLE_CREDENTIALS_JSON={"type":"service_account","project_id":"your-project",...}
```

**Important:** Make sure it's all on ONE line with no line breaks!

### Step 6: (Optional) Set a Default Export Folder

1. Create a folder in your Google Drive where you want exports to go
2. Open the folder and copy the **Folder ID** from the URL:
   ```
   https://drive.google.com/drive/folders/1ABCdefGHIjklMNopQRStuVWxyz
                                          ^^^^^^^^^^^^^^^^^^^^^^^^
                                          This is your Folder ID
   ```
3. In your `.env` file, set:
   ```env
   GOOGLE_DRIVE_FOLDER_ID=1ABCdefGHIjklMNopQRStuVWxyz
   ```

4. **Share the folder** with your service account email:
   - Right-click the folder → "Share"
   - Add the service account email (e.g., `leadgen-exporter@your-project.iam.gserviceaccount.com`)
   - Give it **"Editor"** permissions
   - Click "Share"

---

## How to Use

### Exporting Leads to Google Sheets

1. Go to the **Leads** page in your dashboard
2. Apply any filters you want (source, status, date range, etc.)
3. Click the **"Export to Google Sheets"** button (green button with spreadsheet icon)
4. Wait a few seconds while the export completes
5. The Google Sheet will **automatically open** in a new tab
6. You'll also see a success message with a link to the sheet

### What Gets Exported

The export includes:
- Company Name
- Contact Name & Title
- Phone & Email
- Email Confidence Level
- Website & LinkedIn URLs
- Location (City, Area)
- Source & Status
- Tags & Notes
- Created/Updated Dates

### Sheet Features

✨ **Header row is frozen** - Always visible while scrolling  
✨ **Headers are styled** - Blue background with white text  
✨ **Columns auto-sized** - Optimal width for readability  
✨ **Public link** - Anyone with the link can view (not edit)  

---

## Troubleshooting

### Error: "Google Sheets export not configured"

**Solution:** Make sure you've added the `GOOGLE_CREDENTIALS_JSON` to your `.env` file and restarted the backend server.

### Error: "Permission denied"

**Solution:** 
1. Check that the Google Sheets API and Google Drive API are enabled in your Google Cloud project
2. Make sure the service account has the correct permissions
3. If using a specific folder, ensure the folder is shared with the service account email

### Error: "Invalid credentials"

**Solution:**
1. Verify the JSON in `.env` is valid and complete
2. Make sure it's all on ONE line with no line breaks
3. Regenerate the service account key if needed

### Exports go to "My Drive" instead of my folder

**Solution:** 
1. Set `GOOGLE_DRIVE_FOLDER_ID` in `.env`
2. Share that folder with your service account email with "Editor" permissions
3. Restart the backend

### Sheet doesn't auto-open

**Solution:** Check your browser's pop-up blocker settings. Allow pop-ups for your LeadGen domain.

---

## Security Best Practices

🔒 **Never commit `.env` to git** - It contains sensitive credentials  
🔒 **Restrict service account permissions** - Only grant what's needed  
🔒 **Rotate keys periodically** - Generate new service account keys every 90 days  
🔒 **Monitor usage** - Check Google Cloud Console for unusual API activity  
🔒 **Limit access** - Only share the service account email with necessary folders  

---

## Alternative: Using Your Personal Google Account

If you prefer to use your personal Google account instead of a service account:

1. Follow OAuth2 flow (more complex, requires user consent)
2. Not recommended for server-to-server automation
3. Service accounts are designed for this use case

---

## Additional Resources

- [Google Sheets API Documentation](https://developers.google.com/sheets/api)
- [Google Drive API Documentation](https://developers.google.com/drive/api)
- [Service Account Overview](https://cloud.google.com/iam/docs/service-accounts)
- [Google Cloud Console](https://console.cloud.google.com/)

---

## Need Help?

If you encounter issues not covered in this guide:

1. Check the backend logs for detailed error messages
2. Verify all environment variables are set correctly
3. Ensure APIs are enabled in Google Cloud Console
4. Test the service account credentials using Google's API Explorer
5. Contact your system administrator

---

**That's it!** Once configured, your team can export leads directly to Google Sheets with a single click. 🎉
