"""
Google Sheets integration for exporting leads.

This module provides functions to export lead data directly to Google Sheets
using Google Drive API and Google Sheets API.
"""

import json
import os
from datetime import datetime
from typing import List, Optional, Dict, Any
from google.oauth2 import service_account
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


class GoogleSheetsExporter:
    """Service to export data to Google Sheets."""
    
    SCOPES = [
        'https://www.googleapis.com/auth/spreadsheets',
        'https://www.googleapis.com/auth/drive.file'
    ]
    
    def __init__(self, credentials_json: Optional[str] = None):
        """
        Initialize Google Sheets exporter.
        
        Args:
            credentials_json: JSON string of service account credentials.
                            If not provided, reads from GOOGLE_CREDENTIALS_JSON env var.
        """
        if not credentials_json:
            credentials_json = os.getenv('GOOGLE_CREDENTIALS_JSON')
        
        if not credentials_json:
            raise ValueError("Google credentials not provided. Set GOOGLE_CREDENTIALS_JSON environment variable.")
        
        # Parse credentials JSON
        try:
            creds_dict = json.loads(credentials_json)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid credentials JSON: {e}")
        
        # Create credentials
        self.credentials = service_account.Credentials.from_service_account_info(
            creds_dict,
            scopes=self.SCOPES
        )
        
        # Build services
        self.sheets_service = build('sheets', 'v4', credentials=self.credentials)
        self.drive_service = build('drive', 'v3', credentials=self.credentials)
    
    def export_leads_to_sheets(
        self,
        leads_data: List[Dict[str, Any]],
        sheet_title: Optional[str] = None,
        folder_id: Optional[str] = None
    ) -> Dict[str, str]:
        """
        Export leads to a new Google Sheet.
        
        Args:
            leads_data: List of lead dictionaries to export
            sheet_title: Title for the sheet (default: "Leads Export {date}")
            folder_id: Google Drive folder ID to save to (optional)
            
        Returns:
            Dictionary with 'spreadsheet_id', 'spreadsheet_url', and 'title'
        """
        if not sheet_title:
            sheet_title = f"Leads Export - {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        try:
            # Create a new spreadsheet
            spreadsheet = {
                'properties': {
                    'title': sheet_title
                },
                'sheets': [{
                    'properties': {
                        'title': 'Leads',
                        'gridProperties': {
                            'frozenRowCount': 1  # Freeze header row
                        }
                    }
                }]
            }
            
            spreadsheet = self.sheets_service.spreadsheets().create(
                body=spreadsheet,
                fields='spreadsheetId,spreadsheetUrl'
            ).execute()
            
            spreadsheet_id = spreadsheet.get('spreadsheetId')
            spreadsheet_url = spreadsheet.get('spreadsheetUrl')
            
            # Move to folder if specified
            if folder_id:
                try:
                    # Get current parents
                    file = self.drive_service.files().get(
                        fileId=spreadsheet_id,
                        fields='parents'
                    ).execute()
                    
                    previous_parents = ",".join(file.get('parents', []))
                    
                    # Move the file
                    self.drive_service.files().update(
                        fileId=spreadsheet_id,
                        addParents=folder_id,
                        removeParents=previous_parents,
                        fields='id, parents'
                    ).execute()
                except HttpError as e:
                    print(f"Warning: Could not move file to folder: {e}")
            
            # Prepare data for sheets
            if not leads_data:
                return {
                    'spreadsheet_id': spreadsheet_id,
                    'spreadsheet_url': spreadsheet_url,
                    'title': sheet_title,
                    'error': 'No leads data to export'
                }
            
            # Define headers
            headers = [
                'ID', 'Company Name', 'Contact Name', 'Contact Title',
                'Phone', 'Email', 'Email Confidence', 'Website', 'LinkedIn',
                'City', 'Area', 'Source', 'Status', 'Tags', 'Notes',
                'Created At', 'Updated At'
            ]
            
            # Prepare rows
            rows = [headers]
            for lead in leads_data:
                row = [
                    str(lead.get('id', '')),
                    lead.get('company_name', ''),
                    lead.get('contact_name', ''),
                    lead.get('contact_title', ''),
                    lead.get('phone_public', ''),
                    lead.get('email_found', ''),
                    lead.get('email_confidence', ''),
                    lead.get('website', ''),
                    lead.get('linkedin_url', ''),
                    lead.get('location_city', ''),
                    lead.get('location_area', ''),
                    lead.get('source', ''),
                    lead.get('outreach_status', ''),
                    ', '.join(lead.get('tags', [])) if lead.get('tags') else '',
                    lead.get('notes', ''),
                    str(lead.get('created_at', '')),
                    str(lead.get('updated_at', ''))
                ]
                rows.append(row)
            
            # Update spreadsheet with data
            body = {
                'values': rows
            }
            
            self.sheets_service.spreadsheets().values().update(
                spreadsheetId=spreadsheet_id,
                range='Leads!A1',
                valueInputOption='RAW',
                body=body
            ).execute()
            
            # Format the header row (bold, background color)
            requests = [
                {
                    'repeatCell': {
                        'range': {
                            'sheetId': 0,
                            'startRowIndex': 0,
                            'endRowIndex': 1
                        },
                        'cell': {
                            'userEnteredFormat': {
                                'backgroundColor': {
                                    'red': 0.2,
                                    'green': 0.6,
                                    'blue': 0.9
                                },
                                'textFormat': {
                                    'bold': True,
                                    'foregroundColor': {
                                        'red': 1.0,
                                        'green': 1.0,
                                        'blue': 1.0
                                    }
                                }
                            }
                        },
                        'fields': 'userEnteredFormat(backgroundColor,textFormat)'
                    }
                },
                {
                    'autoResizeDimensions': {
                        'dimensions': {
                            'sheetId': 0,
                            'dimension': 'COLUMNS',
                            'startIndex': 0,
                            'endIndex': len(headers)
                        }
                    }
                }
            ]
            
            self.sheets_service.spreadsheets().batchUpdate(
                spreadsheetId=spreadsheet_id,
                body={'requests': requests}
            ).execute()
            
            # Make the sheet publicly readable (anyone with link can view)
            try:
                permission = {
                    'type': 'anyone',
                    'role': 'reader'
                }
                self.drive_service.permissions().create(
                    fileId=spreadsheet_id,
                    body=permission
                ).execute()
            except HttpError as e:
                print(f"Warning: Could not set public permissions: {e}")
            
            return {
                'spreadsheet_id': spreadsheet_id,
                'spreadsheet_url': spreadsheet_url,
                'title': sheet_title,
                'rows_exported': len(leads_data)
            }
            
        except HttpError as error:
            raise Exception(f"Google Sheets API error: {error}")
        except Exception as error:
            raise Exception(f"Failed to export to Google Sheets: {error}")


# Helper function for direct use
def export_to_google_sheets(
    leads_data: List[Dict[str, Any]],
    sheet_title: Optional[str] = None,
    folder_id: Optional[str] = None,
    credentials_json: Optional[str] = None
) -> Dict[str, str]:
    """
    Export leads data to Google Sheets.
    
    Args:
        leads_data: List of lead dictionaries
        sheet_title: Optional title for the sheet
        folder_id: Optional Google Drive folder ID
        credentials_json: Optional credentials JSON string
        
    Returns:
        Dictionary with spreadsheet information
    """
    exporter = GoogleSheetsExporter(credentials_json)
    return exporter.export_leads_to_sheets(leads_data, sheet_title, folder_id)
