# 🎫 Company Support Portal

A comprehensive web-based support ticket management system built with Streamlit for handling customer support requests efficiently.

## 🌟 Features

### Multi-Role Access System
- **Admin**: Full access to all tickets and system management
- **Support Agent**: Manage and respond to tickets, update statuses
- **Customer**: Create tickets, view own tickets, add comments

### Core Functionality

#### 1. Ticket Management
- Create new support tickets with detailed information
- Categorize tickets (Technical, Billing, Account, Product, General)
- Set priority levels (Low, Medium, High, Critical)
- Track ticket status (Open, In Progress, Resolved, Closed)
- Assign tickets to support agents

#### 2. Interactive Dashboard
- Real-time metrics:
  - Total tickets count
  - Open tickets
  - In-progress tickets
  - Resolved tickets
- Visual analytics:
  - Tickets by status (bar chart)
  - Tickets by priority (bar chart)
  - Recent tickets table

#### 3. Communication System
- Add comments to tickets
- Track conversation history
- Timestamp all interactions
- User attribution for all comments

#### 4. Ticket Filtering & Search
- Filter by status (All, Open, In Progress, Resolved, Closed)
- Filter by category
- View personal tickets (My Tickets)
- View all tickets (Admin/Agent only)

#### 5. Status Management
- Update ticket status in real-time
- Track last updated timestamp
- Automatic status workflow
- Visual status indicators with emojis

## 🚀 Quick Start

### Installation

1. Install dependencies:
```bash
pip install -r support_requirements.txt
```

2. Run the application:
```bash
streamlit run support_app.py
```

3. Access the portal at: `http://localhost:8501`

## 👥 Demo Accounts

### Admin Account
- **Username**: `admin`
- **Password**: `admin123`
- **Access**: Full system access, all tickets, user management

### Support Agent Account
- **Username**: `support`
- **Password**: `support123`
- **Access**: View and manage all tickets, update statuses

### Customer Account
- **Username**: `customer`
- **Password**: `customer123`
- **Access**: Create tickets, view own tickets, add comments

## 📋 How to Use

### For Customers

1. **Login** with customer credentials
2. **Create Ticket**:
   - Click "Create Ticket" in sidebar
   - Fill in title and description
   - Select category and priority
   - Submit ticket
3. **Track Tickets**:
   - View "My Tickets" to see all your tickets
   - Add comments for additional information
   - Monitor status updates

### For Support Agents

1. **Login** with agent credentials
2. **View Dashboard**:
   - See overall ticket metrics
   - Identify high-priority items
3. **Manage Tickets**:
   - Access "All Tickets"
   - Filter by status or category
   - Update ticket status
   - Add responses via comments
4. **Respond to Customers**:
   - Add detailed comments
   - Update status as work progresses
   - Close resolved tickets

### For Admins

1. **Login** with admin credentials
2. **Monitor System**:
   - View comprehensive dashboard
   - Track team performance
   - Identify bottlenecks
3. **Manage All Tickets**:
   - Full access to all tickets
   - Reassign tickets
   - Override statuses
   - Generate sample data for testing

## 🎨 Features Breakdown

### Ticket Creation Form
- **Title**: Brief summary of the issue
- **Description**: Detailed explanation
- **Category**: Issue classification
- **Priority**: Urgency level
- **Auto-assignment**: Automatic ticket ID generation

### Ticket Display
- **Card-based layout**: Easy to scan and read
- **Color-coded priorities**: Visual priority indicators
  - 🟢 Low
  - 🟡 Medium
  - 🟠 High
  - 🔴 Critical
- **Status indicators**: Quick status identification
  - 🆕 Open
  - ⏳ In Progress
  - ✅ Resolved
  - 🔒 Closed

### Dashboard Analytics
- **Real-time metrics**: Live ticket counts
- **Visual charts**: Bar charts for status and priority distribution
- **Recent activity**: Latest 5 tickets displayed
- **Responsive design**: Works on all screen sizes

## 🔧 Technical Details

### Technology Stack
- **Framework**: Streamlit
- **Data Management**: Pandas, NumPy
- **Session Management**: Streamlit session state
- **Authentication**: Simple credential-based (demo)

### Data Structure

Each ticket contains:
```python
{
    'id': int,                    # Unique ticket ID
    'title': str,                 # Ticket title
    'description': str,           # Detailed description
    'category': str,              # Category type
    'priority': str,              # Priority level
    'status': str,                # Current status
    'created_by': str,            # Creator username
    'assigned_to': str,           # Assigned agent
    'created_at': str,            # Creation timestamp
    'updated_at': str,            # Last update timestamp
    'comments': list              # Comment history
}
```

## 📊 Sample Data

The system includes a "Generate Sample Data" feature that creates:
- 15 sample tickets
- Various categories and priorities
- Different status states
- Realistic timestamps (0-30 days old)
- Pre-assigned tickets

## 🔐 Security Notes

**Important**: This is a demo application with simplified authentication.

For production use, implement:
- Proper password hashing (bcrypt, argon2)
- Database backend (PostgreSQL, MySQL)
- Session management with tokens
- HTTPS/SSL encryption
- Role-based access control (RBAC)
- Input validation and sanitization
- Rate limiting
- Audit logging

## 🎯 Use Cases

### Customer Support Teams
- Track customer issues
- Manage support queue
- Prioritize urgent requests
- Maintain communication history

### IT Help Desk
- Handle technical support tickets
- Track resolution times
- Categorize issue types
- Monitor team workload

### Product Support
- Collect product feedback
- Track bug reports
- Manage feature requests
- Communicate with users

### General Business Support
- Handle billing inquiries
- Manage account issues
- Process general requests
- Maintain customer relationships

## 🚀 Future Enhancements

Potential additions:
- Email notifications
- File attachments
- SLA tracking
- Advanced search
- Ticket templates
- Knowledge base integration
- Analytics reports
- Export functionality
- Mobile app
- API integration

## 📝 Notes

- Tickets are stored in session state (resets on restart)
- For production, integrate with a database
- Customize categories and priorities as needed
- Adjust user roles based on organization structure

## 🎉 Getting Started

1. Run the application
2. Click "Demo Login" for quick access
3. Click "Generate Sample Data" to populate tickets
4. Explore different user roles
5. Create and manage tickets

Enjoy your new support portal! 🎫
