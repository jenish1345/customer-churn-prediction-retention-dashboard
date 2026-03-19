import sqlite3
from datetime import datetime
import hashlib
import json
from typing import List, Dict, Optional

class Database:
    def __init__(self, db_name='support_system.db'):
        self.db_name = db_name
        self.init_database()
    
    def get_connection(self):
        """Create database connection"""
        conn = sqlite3.connect(self.db_name)
        conn.row_factory = sqlite3.Row
        return conn
    
    def init_database(self):
        """Initialize database with all required tables"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                full_name TEXT NOT NULL,
                role TEXT NOT NULL CHECK(role IN ('admin', 'agent', 'customer')),
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Tickets table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS tickets (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                category TEXT NOT NULL CHECK(category IN ('Technical', 'Billing', 'Account', 'Product', 'General')),
                priority TEXT NOT NULL CHECK(priority IN ('Low', 'Medium', 'High', 'Critical')),
                status TEXT NOT NULL CHECK(status IN ('Open', 'In Progress', 'Resolved', 'Closed')),
                created_by INTEGER NOT NULL,
                assigned_to INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                resolved_at TIMESTAMP,
                FOREIGN KEY (created_by) REFERENCES users(id),
                FOREIGN KEY (assigned_to) REFERENCES users(id)
            )
        ''')
        
        # Comments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                comment_text TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                is_internal BOOLEAN DEFAULT 0,
                FOREIGN KEY (ticket_id) REFERENCES tickets(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Ticket history/audit log
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS ticket_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                action TEXT NOT NULL,
                old_value TEXT,
                new_value TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (ticket_id) REFERENCES tickets(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Attachments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attachments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticket_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                filename TEXT NOT NULL,
                filepath TEXT NOT NULL,
                file_size INTEGER,
                mime_type TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (ticket_id) REFERENCES tickets(id) ON DELETE CASCADE,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        
        # Categories table (for dynamic categories)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # SLA (Service Level Agreement) table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS sla_policies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                priority TEXT NOT NULL,
                response_time_hours INTEGER NOT NULL,
                resolution_time_hours INTEGER NOT NULL,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        conn.commit()
        conn.close()
        
        # Insert default data
        self.insert_default_data()
    
    def hash_password(self, password: str) -> str:
        """Hash password using SHA-256"""
        return hashlib.sha256(password.encode()).hexdigest()
    
    def insert_default_data(self):
        """Insert default users and categories"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Check if users exist
        cursor.execute("SELECT COUNT(*) FROM users")
        if cursor.fetchone()[0] == 0:
            # Insert default users
            default_users = [
                ('admin', 'admin123', 'admin@company.com', 'Admin User', 'admin'),
                ('support', 'support123', 'support@company.com', 'Support Agent', 'agent'),
                ('customer', 'customer123', 'customer@company.com', 'John Doe', 'customer'),
                ('agent1', 'agent123', 'agent1@company.com', 'Jane Smith', 'agent'),
                ('customer2', 'customer123', 'customer2@company.com', 'Alice Johnson', 'customer')
            ]
            
            for username, password, email, full_name, role in default_users:
                cursor.execute('''
                    INSERT INTO users (username, password_hash, email, full_name, role)
                    VALUES (?, ?, ?, ?, ?)
                ''', (username, self.hash_password(password), email, full_name, role))
        
        # Check if categories exist
        cursor.execute("SELECT COUNT(*) FROM categories")
        if cursor.fetchone()[0] == 0:
            categories = [
                ('Technical', 'Technical issues and bugs'),
                ('Billing', 'Billing and payment related'),
                ('Account', 'Account management and access'),
                ('Product', 'Product features and requests'),
                ('General', 'General inquiries')
            ]
            
            for name, description in categories:
                cursor.execute('''
                    INSERT INTO categories (name, description)
                    VALUES (?, ?)
                ''', (name, description))
        
        # Check if SLA policies exist
        cursor.execute("SELECT COUNT(*) FROM sla_policies")
        if cursor.fetchone()[0] == 0:
            sla_policies = [
                ('Low', 48, 168),      # 2 days response, 7 days resolution
                ('Medium', 24, 72),    # 1 day response, 3 days resolution
                ('High', 8, 24),       # 8 hours response, 1 day resolution
                ('Critical', 2, 8)     # 2 hours response, 8 hours resolution
            ]
            
            for priority, response, resolution in sla_policies:
                cursor.execute('''
                    INSERT INTO sla_policies (priority, response_time_hours, resolution_time_hours)
                    VALUES (?, ?, ?)
                ''', (priority, response, resolution))
        
        conn.commit()
        conn.close()
    
    # User Management
    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """Authenticate user and return user data"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        password_hash = self.hash_password(password)
        cursor.execute('''
            SELECT id, username, email, full_name, role, is_active
            FROM users
            WHERE username = ? AND password_hash = ? AND is_active = 1
        ''', (username, password_hash))
        
        user = cursor.fetchone()
        
        if user:
            # Update last login
            cursor.execute('''
                UPDATE users SET last_login = CURRENT_TIMESTAMP
                WHERE id = ?
            ''', (user['id'],))
            conn.commit()
            
            user_dict = dict(user)
            conn.close()
            return user_dict
        
        conn.close()
        return None
    
    def create_user(self, username: str, password: str, email: str, full_name: str, role: str) -> int:
        """Create new user"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        password_hash = self.hash_password(password)
        cursor.execute('''
            INSERT INTO users (username, password_hash, email, full_name, role)
            VALUES (?, ?, ?, ?, ?)
        ''', (username, password_hash, email, full_name, role))
        
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return user_id
    
    def get_user_by_id(self, user_id: int) -> Optional[Dict]:
        """Get user by ID"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT id, username, email, full_name, role, created_at, last_login
            FROM users WHERE id = ?
        ''', (user_id,))
        
        user = cursor.fetchone()
        conn.close()
        
        return dict(user) if user else None
    
    def get_all_users(self, role: Optional[str] = None) -> List[Dict]:
        """Get all users, optionally filtered by role"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if role:
            cursor.execute('''
                SELECT id, username, email, full_name, role, created_at, last_login, is_active
                FROM users WHERE role = ? ORDER BY full_name
            ''', (role,))
        else:
            cursor.execute('''
                SELECT id, username, email, full_name, role, created_at, last_login, is_active
                FROM users ORDER BY full_name
            ''')
        
        users = cursor.fetchall()
        conn.close()
        
        return [dict(user) for user in users]
    
    # Ticket Management
    def create_ticket(self, title: str, description: str, category: str, 
                     priority: str, created_by: int, assigned_to: Optional[int] = None) -> int:
        """Create new ticket"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO tickets (title, description, category, priority, status, created_by, assigned_to)
            VALUES (?, ?, ?, ?, 'Open', ?, ?)
        ''', (title, description, category, priority, created_by, assigned_to))
        
        ticket_id = cursor.lastrowid
        
        # Log ticket creation
        cursor.execute('''
            INSERT INTO ticket_history (ticket_id, user_id, action, new_value)
            VALUES (?, ?, 'created', ?)
        ''', (ticket_id, created_by, f'Ticket created with priority {priority}'))
        
        conn.commit()
        conn.close()
        return ticket_id
    
    def get_ticket_by_id(self, ticket_id: int) -> Optional[Dict]:
        """Get ticket by ID with user details"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT 
                t.*,
                u1.username as created_by_username,
                u1.full_name as created_by_name,
                u2.username as assigned_to_username,
                u2.full_name as assigned_to_name
            FROM tickets t
            LEFT JOIN users u1 ON t.created_by = u1.id
            LEFT JOIN users u2 ON t.assigned_to = u2.id
            WHERE t.id = ?
        ''', (ticket_id,))
        
        ticket = cursor.fetchone()
        conn.close()
        
        return dict(ticket) if ticket else None
    
    def get_all_tickets(self, status: Optional[str] = None, 
                       created_by: Optional[int] = None,
                       assigned_to: Optional[int] = None,
                       priority: Optional[str] = None) -> List[Dict]:
        """Get all tickets with filters"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        query = '''
            SELECT 
                t.*,
                u1.username as created_by_username,
                u1.full_name as created_by_name,
                u2.username as assigned_to_username,
                u2.full_name as assigned_to_name
            FROM tickets t
            LEFT JOIN users u1 ON t.created_by = u1.id
            LEFT JOIN users u2 ON t.assigned_to = u2.id
            WHERE 1=1
        '''
        params = []
        
        if status:
            query += ' AND t.status = ?'
            params.append(status)
        
        if created_by:
            query += ' AND t.created_by = ?'
            params.append(created_by)
        
        if assigned_to:
            query += ' AND t.assigned_to = ?'
            params.append(assigned_to)
        
        if priority:
            query += ' AND t.priority = ?'
            params.append(priority)
        
        query += ' ORDER BY t.created_at DESC'
        
        cursor.execute(query, params)
        tickets = cursor.fetchall()
        conn.close()
        
        return [dict(ticket) for ticket in tickets]
    
    def update_ticket_status(self, ticket_id: int, new_status: str, user_id: int) -> bool:
        """Update ticket status"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        # Get old status
        cursor.execute('SELECT status FROM tickets WHERE id = ?', (ticket_id,))
        result = cursor.fetchone()
        if not result:
            conn.close()
            return False
        
        old_status = result['status']
        
        # Update status
        cursor.execute('''
            UPDATE tickets 
            SET status = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (new_status, ticket_id))
        
        # If resolved or closed, set resolved_at
        if new_status in ['Resolved', 'Closed']:
            cursor.execute('''
                UPDATE tickets 
                SET resolved_at = CURRENT_TIMESTAMP
                WHERE id = ? AND resolved_at IS NULL
            ''', (ticket_id,))
        
        # Log status change
        cursor.execute('''
            INSERT INTO ticket_history (ticket_id, user_id, action, old_value, new_value)
            VALUES (?, ?, 'status_changed', ?, ?)
        ''', (ticket_id, user_id, old_status, new_status))
        
        conn.commit()
        conn.close()
        return True
    
    def assign_ticket(self, ticket_id: int, assigned_to: int, user_id: int) -> bool:
        """Assign ticket to agent"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            UPDATE tickets 
            SET assigned_to = ?, updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
        ''', (assigned_to, ticket_id))
        
        # Log assignment
        cursor.execute('''
            INSERT INTO ticket_history (ticket_id, user_id, action, new_value)
            VALUES (?, ?, 'assigned', ?)
        ''', (ticket_id, user_id, str(assigned_to)))
        
        conn.commit()
        conn.close()
        return True
    
    # Comment Management
    def add_comment(self, ticket_id: int, user_id: int, comment_text: str, is_internal: bool = False) -> int:
        """Add comment to ticket"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO comments (ticket_id, user_id, comment_text, is_internal)
            VALUES (?, ?, ?, ?)
        ''', (ticket_id, user_id, comment_text, is_internal))
        
        comment_id = cursor.lastrowid
        
        # Update ticket updated_at
        cursor.execute('''
            UPDATE tickets SET updated_at = CURRENT_TIMESTAMP WHERE id = ?
        ''', (ticket_id,))
        
        # Log comment
        cursor.execute('''
            INSERT INTO ticket_history (ticket_id, user_id, action, new_value)
            VALUES (?, ?, 'comment_added', ?)
        ''', (ticket_id, user_id, 'Comment added'))
        
        conn.commit()
        conn.close()
        return comment_id
    
    def get_ticket_comments(self, ticket_id: int, include_internal: bool = False) -> List[Dict]:
        """Get all comments for a ticket"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        if include_internal:
            cursor.execute('''
                SELECT c.*, u.username, u.full_name, u.role
                FROM comments c
                JOIN users u ON c.user_id = u.id
                WHERE c.ticket_id = ?
                ORDER BY c.created_at ASC
            ''', (ticket_id,))
        else:
            cursor.execute('''
                SELECT c.*, u.username, u.full_name, u.role
                FROM comments c
                JOIN users u ON c.user_id = u.id
                WHERE c.ticket_id = ? AND c.is_internal = 0
                ORDER BY c.created_at ASC
            ''', (ticket_id,))
        
        comments = cursor.fetchall()
        conn.close()
        
        return [dict(comment) for comment in comments]
    
    # Analytics and Reports
    def get_ticket_statistics(self) -> Dict:
        """Get overall ticket statistics"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        stats = {}
        
        # Total tickets
        cursor.execute('SELECT COUNT(*) as total FROM tickets')
        stats['total_tickets'] = cursor.fetchone()['total']
        
        # By status
        cursor.execute('''
            SELECT status, COUNT(*) as count
            FROM tickets
            GROUP BY status
        ''')
        stats['by_status'] = {row['status']: row['count'] for row in cursor.fetchall()}
        
        # By priority
        cursor.execute('''
            SELECT priority, COUNT(*) as count
            FROM tickets
            GROUP BY priority
        ''')
        stats['by_priority'] = {row['priority']: row['count'] for row in cursor.fetchall()}
        
        # By category
        cursor.execute('''
            SELECT category, COUNT(*) as count
            FROM tickets
            GROUP BY category
        ''')
        stats['by_category'] = {row['category']: row['count'] for row in cursor.fetchall()}
        
        # Average resolution time (in hours)
        cursor.execute('''
            SELECT AVG(
                (julianday(resolved_at) - julianday(created_at)) * 24
            ) as avg_resolution_hours
            FROM tickets
            WHERE resolved_at IS NOT NULL
        ''')
        result = cursor.fetchone()
        stats['avg_resolution_hours'] = round(result['avg_resolution_hours'], 2) if result['avg_resolution_hours'] else 0
        
        conn.close()
        return stats
    
    def get_agent_performance(self, agent_id: int) -> Dict:
        """Get performance metrics for an agent"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        performance = {}
        
        # Total assigned tickets
        cursor.execute('''
            SELECT COUNT(*) as total
            FROM tickets
            WHERE assigned_to = ?
        ''', (agent_id,))
        performance['total_assigned'] = cursor.fetchone()['total']
        
        # Resolved tickets
        cursor.execute('''
            SELECT COUNT(*) as resolved
            FROM tickets
            WHERE assigned_to = ? AND status IN ('Resolved', 'Closed')
        ''', (agent_id,))
        performance['resolved'] = cursor.fetchone()['resolved']
        
        # Average resolution time
        cursor.execute('''
            SELECT AVG(
                (julianday(resolved_at) - julianday(created_at)) * 24
            ) as avg_hours
            FROM tickets
            WHERE assigned_to = ? AND resolved_at IS NOT NULL
        ''', (agent_id,))
        result = cursor.fetchone()
        performance['avg_resolution_hours'] = round(result['avg_hours'], 2) if result['avg_hours'] else 0
        
        conn.close()
        return performance
    
    # Ticket History
    def get_ticket_history(self, ticket_id: int) -> List[Dict]:
        """Get complete history of a ticket"""
        conn = self.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            SELECT th.*, u.username, u.full_name
            FROM ticket_history th
            JOIN users u ON th.user_id = u.id
            WHERE th.ticket_id = ?
            ORDER BY th.created_at DESC
        ''', (ticket_id,))
        
        history = cursor.fetchall()
        conn.close()
        
        return [dict(h) for h in history]
    
    def close_connection(self):
        """Close database connection"""
        pass  # Using context manager, connections auto-close

# Singleton instance
_db_instance = None

def get_database() -> Database:
    """Get database singleton instance"""
    global _db_instance
    if _db_instance is None:
        _db_instance = Database()
    return _db_instance
