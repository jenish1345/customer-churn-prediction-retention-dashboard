"""
Backend API Layer for Support System
Handles all business logic and database operations
"""

from typing import List, Dict, Optional, Tuple
from database import get_database
from datetime import datetime, timedelta

class SupportAPI:
    def __init__(self):
        self.db = get_database()
    
    # Authentication & Authorization
    def login(self, username: str, password: str) -> Tuple[bool, Optional[Dict], str]:
        """
        Authenticate user
        Returns: (success, user_data, message)
        """
        user = self.db.authenticate_user(username, password)
        
        if user:
            return True, user, "Login successful"
        else:
            return False, None, "Invalid username or password"
    
    def register_user(self, username: str, password: str, email: str, 
                     full_name: str, role: str = 'customer') -> Tuple[bool, Optional[int], str]:
        """
        Register new user
        Returns: (success, user_id, message)
        """
        try:
            # Validate inputs
            if len(password) < 6:
                return False, None, "Password must be at least 6 characters"
            
            if '@' not in email:
                return False, None, "Invalid email address"
            
            if role not in ['admin', 'agent', 'customer']:
                return False, None, "Invalid role"
            
            user_id = self.db.create_user(username, password, email, full_name, role)
            return True, user_id, "User registered successfully"
        
        except Exception as e:
            return False, None, f"Registration failed: {str(e)}"
    
    def get_user_info(self, user_id: int) -> Optional[Dict]:
        """Get user information"""
        return self.db.get_user_by_id(user_id)
    
    def get_all_agents(self) -> List[Dict]:
        """Get all support agents"""
        return self.db.get_all_users(role='agent')
    
    # Ticket Operations
    def create_ticket(self, title: str, description: str, category: str,
                     priority: str, created_by: int) -> Tuple[bool, Optional[int], str]:
        """
        Create new support ticket
        Returns: (success, ticket_id, message)
        """
        try:
            # Validate inputs
            if not title or len(title) < 5:
                return False, None, "Title must be at least 5 characters"
            
            if not description or len(description) < 10:
                return False, None, "Description must be at least 10 characters"
            
            if category not in ['Technical', 'Billing', 'Account', 'Product', 'General']:
                return False, None, "Invalid category"
            
            if priority not in ['Low', 'Medium', 'High', 'Critical']:
                return False, None, "Invalid priority"
            
            # Auto-assign to available agent (simple round-robin)
            agents = self.get_all_agents()
            assigned_to = None
            
            if agents:
                # Get agent with least open tickets
                agent_loads = []
                for agent in agents:
                    open_tickets = len(self.db.get_all_tickets(
                        status='Open', 
                        assigned_to=agent['id']
                    ))
                    agent_loads.append((agent['id'], open_tickets))
                
                # Sort by load and assign to least loaded agent
                agent_loads.sort(key=lambda x: x[1])
                assigned_to = agent_loads[0][0] if agent_loads else None
            
            ticket_id = self.db.create_ticket(
                title, description, category, priority, created_by, assigned_to
            )
            
            return True, ticket_id, f"Ticket #{ticket_id} created successfully"
        
        except Exception as e:
            return False, None, f"Failed to create ticket: {str(e)}"
    
    def get_ticket(self, ticket_id: int, user_id: int, user_role: str) -> Tuple[bool, Optional[Dict], str]:
        """
        Get ticket details with authorization check
        Returns: (success, ticket_data, message)
        """
        ticket = self.db.get_ticket_by_id(ticket_id)
        
        if not ticket:
            return False, None, "Ticket not found"
        
        # Authorization check
        if user_role == 'customer' and ticket['created_by'] != user_id:
            return False, None, "Access denied"
        
        # Get comments
        include_internal = user_role in ['admin', 'agent']
        comments = self.db.get_ticket_comments(ticket_id, include_internal)
        ticket['comments'] = comments
        
        # Get history
        if user_role in ['admin', 'agent']:
            history = self.db.get_ticket_history(ticket_id)
            ticket['history'] = history
        
        return True, ticket, "Success"
    
    def get_tickets(self, user_id: int, user_role: str, 
                   status: Optional[str] = None,
                   priority: Optional[str] = None,
                   assigned_to_me: bool = False) -> List[Dict]:
        """Get tickets based on user role and filters"""
        
        if user_role == 'customer':
            # Customers see only their tickets
            tickets = self.db.get_all_tickets(
                status=status,
                created_by=user_id,
                priority=priority
            )
        elif user_role == 'agent':
            if assigned_to_me:
                # Agent's assigned tickets
                tickets = self.db.get_all_tickets(
                    status=status,
                    assigned_to=user_id,
                    priority=priority
                )
            else:
                # All tickets for agents
                tickets = self.db.get_all_tickets(
                    status=status,
                    priority=priority
                )
        else:  # admin
            # Admins see all tickets
            tickets = self.db.get_all_tickets(
                status=status,
                priority=priority
            )
        
        return tickets
    
    def update_ticket_status(self, ticket_id: int, new_status: str, 
                           user_id: int, user_role: str) -> Tuple[bool, str]:
        """
        Update ticket status
        Returns: (success, message)
        """
        # Authorization check
        if user_role not in ['admin', 'agent']:
            return False, "Only agents and admins can update ticket status"
        
        if new_status not in ['Open', 'In Progress', 'Resolved', 'Closed']:
            return False, "Invalid status"
        
        success = self.db.update_ticket_status(ticket_id, new_status, user_id)
        
        if success:
            return True, f"Ticket status updated to {new_status}"
        else:
            return False, "Failed to update ticket status"
    
    def assign_ticket(self, ticket_id: int, agent_id: int, 
                     user_id: int, user_role: str) -> Tuple[bool, str]:
        """
        Assign ticket to agent
        Returns: (success, message)
        """
        # Authorization check
        if user_role not in ['admin', 'agent']:
            return False, "Only agents and admins can assign tickets"
        
        # Verify agent exists
        agent = self.db.get_user_by_id(agent_id)
        if not agent or agent['role'] != 'agent':
            return False, "Invalid agent"
        
        success = self.db.assign_ticket(ticket_id, agent_id, user_id)
        
        if success:
            return True, f"Ticket assigned to {agent['full_name']}"
        else:
            return False, "Failed to assign ticket"
    
    # Comment Operations
    def add_comment(self, ticket_id: int, user_id: int, user_role: str,
                   comment_text: str, is_internal: bool = False) -> Tuple[bool, Optional[int], str]:
        """
        Add comment to ticket
        Returns: (success, comment_id, message)
        """
        try:
            if not comment_text or len(comment_text) < 1:
                return False, None, "Comment cannot be empty"
            
            # Only agents/admins can add internal comments
            if is_internal and user_role not in ['admin', 'agent']:
                is_internal = False
            
            # Check if user has access to ticket
            ticket = self.db.get_ticket_by_id(ticket_id)
            if not ticket:
                return False, None, "Ticket not found"
            
            if user_role == 'customer' and ticket['created_by'] != user_id:
                return False, None, "Access denied"
            
            comment_id = self.db.add_comment(ticket_id, user_id, comment_text, is_internal)
            return True, comment_id, "Comment added successfully"
        
        except Exception as e:
            return False, None, f"Failed to add comment: {str(e)}"
    
    def get_comments(self, ticket_id: int, user_id: int, user_role: str) -> List[Dict]:
        """Get comments for a ticket"""
        # Check access
        ticket = self.db.get_ticket_by_id(ticket_id)
        if not ticket:
            return []
        
        if user_role == 'customer' and ticket['created_by'] != user_id:
            return []
        
        include_internal = user_role in ['admin', 'agent']
        return self.db.get_ticket_comments(ticket_id, include_internal)
    
    # Analytics & Reports
    def get_dashboard_stats(self, user_id: int, user_role: str) -> Dict:
        """Get dashboard statistics based on user role"""
        stats = self.db.get_ticket_statistics()
        
        if user_role == 'customer':
            # Customer-specific stats
            my_tickets = self.db.get_all_tickets(created_by=user_id)
            stats['my_tickets'] = len(my_tickets)
            stats['my_open'] = len([t for t in my_tickets if t['status'] == 'Open'])
            stats['my_resolved'] = len([t for t in my_tickets if t['status'] in ['Resolved', 'Closed']])
        
        elif user_role == 'agent':
            # Agent-specific stats
            performance = self.db.get_agent_performance(user_id)
            stats['agent_performance'] = performance
            
            assigned_tickets = self.db.get_all_tickets(assigned_to=user_id)
            stats['assigned_to_me'] = len(assigned_tickets)
            stats['my_open'] = len([t for t in assigned_tickets if t['status'] == 'Open'])
        
        return stats
    
    def get_ticket_history(self, ticket_id: int, user_id: int, user_role: str) -> Tuple[bool, List[Dict], str]:
        """Get ticket history"""
        # Authorization check
        if user_role not in ['admin', 'agent']:
            return False, [], "Access denied"
        
        history = self.db.get_ticket_history(ticket_id)
        return True, history, "Success"
    
    def get_agent_performance_report(self, agent_id: int) -> Dict:
        """Get detailed performance report for an agent"""
        performance = self.db.get_agent_performance(agent_id)
        agent = self.db.get_user_by_id(agent_id)
        
        if agent:
            performance['agent_name'] = agent['full_name']
            performance['agent_email'] = agent['email']
        
        # Calculate resolution rate
        if performance['total_assigned'] > 0:
            performance['resolution_rate'] = round(
                (performance['resolved'] / performance['total_assigned']) * 100, 2
            )
        else:
            performance['resolution_rate'] = 0
        
        return performance
    
    def get_sla_compliance(self) -> Dict:
        """Get SLA compliance metrics"""
        # This would calculate how many tickets meet SLA requirements
        # For now, returning basic structure
        return {
            'total_tickets': 0,
            'within_sla': 0,
            'breached_sla': 0,
            'compliance_rate': 0
        }
    
    # Search & Filter
    def search_tickets(self, query: str, user_id: int, user_role: str) -> List[Dict]:
        """Search tickets by title or description"""
        all_tickets = self.get_tickets(user_id, user_role)
        
        query_lower = query.lower()
        results = []
        
        for ticket in all_tickets:
            if (query_lower in ticket['title'].lower() or 
                query_lower in ticket['description'].lower()):
                results.append(ticket)
        
        return results
    
    # Bulk Operations
    def bulk_update_status(self, ticket_ids: List[int], new_status: str,
                          user_id: int, user_role: str) -> Tuple[int, int]:
        """
        Bulk update ticket status
        Returns: (success_count, failure_count)
        """
        if user_role not in ['admin', 'agent']:
            return 0, len(ticket_ids)
        
        success_count = 0
        failure_count = 0
        
        for ticket_id in ticket_ids:
            success = self.db.update_ticket_status(ticket_id, new_status, user_id)
            if success:
                success_count += 1
            else:
                failure_count += 1
        
        return success_count, failure_count
    
    def bulk_assign_tickets(self, ticket_ids: List[int], agent_id: int,
                           user_id: int, user_role: str) -> Tuple[int, int]:
        """
        Bulk assign tickets to agent
        Returns: (success_count, failure_count)
        """
        if user_role not in ['admin', 'agent']:
            return 0, len(ticket_ids)
        
        success_count = 0
        failure_count = 0
        
        for ticket_id in ticket_ids:
            success = self.db.assign_ticket(ticket_id, agent_id, user_id)
            if success:
                success_count += 1
            else:
                failure_count += 1
        
        return success_count, failure_count

# Singleton instance
_api_instance = None

def get_api() -> SupportAPI:
    """Get API singleton instance"""
    global _api_instance
    if _api_instance is None:
        _api_instance = SupportAPI()
    return _api_instance
