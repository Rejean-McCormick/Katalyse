"""Owner port boundaries. Demo receipts are explicitly synthetic and never production evidence."""
from abc import ABC,abstractmethod
from .security import Fault
class OwnerPort(ABC):
    @abstractmethod
    def resolve_context(self, principal, project_ref, context_ref): ...
    @abstractmethod
    def authorize(self, principal, action, resource): ...
    @abstractmethod
    def resolve_receipt(self, principal, receipt_ref, binding): ...
class UnqualifiedOwnerPort(OwnerPort):
    def resolve_context(self,*args): raise Fault(503,'OWNER_UNAVAILABLE')
    def authorize(self,*args): raise Fault(503,'OWNER_UNAVAILABLE')
    def resolve_receipt(self,*args): raise Fault(503,'OWNER_UNAVAILABLE')
class DemoOwnerPort(OwnerPort):
    def resolve_context(self,p,project_ref,context_ref):
        # Isolated fixture projects only; no real Konnaxion authority is asserted.
        if project_ref['owner']!='demo-konnaxion' or context_ref['owner']!='demo-konnaxion' or project_ref['kind']!='project' or context_ref['kind']!='context' or project_ref['scope']!=p.scope or context_ref['scope']!=p.scope:
            raise Fault(403,'POLICY_DENIED','Only demo project/context references are admitted')
        return p.scope
    def authorize(self,p,action,resource):
        if resource.get('scope',p.scope)!=p.scope: raise Fault(404,'NOT_FOUND')
        return True
    def resolve_receipt(self,*args): raise Fault(503,'ADAPTER_DISABLED','External owner receipts are not qualified in this build')
