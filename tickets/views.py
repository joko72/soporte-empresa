from django.contrib import messages
from django.shortcuts import render
from django.urls import reverse_lazy
from django.views.generic import ListView, CreateView, UpdateView, DeleteView
from django.db.models import Q, Count
from .models import Ticket

class TicketListView(ListView):
    model = Ticket
    template_name = "tickets/ticket_list.html"
    context_object_name = "tickets"
    ordering = ["-fecha_creacion"]
    paginate_by = 5
    
    def get_queryset(self):
        queryset = super().get_queryset()
        estado = self.request.GET.get('estado', '')
        prioridad = self.request.GET.get('prioridad', '')
        busqueda = self.request.GET.get('q', '')
        
        if estado:
            queryset = queryset.filter(estado=estado)
        if prioridad:
            queryset = queryset.filter(prioridad=prioridad)
        if busqueda:
            queryset = queryset.filter(
                Q(titulo__icontains=busqueda) | 
                Q(email_contacto__icontains=busqueda)
            )
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['estado_actual'] = self.request.GET.get('estado', '')
        context['prioridad_actual'] = self.request.GET.get('prioridad', '')
        context['busqueda_actual'] = self.request.GET.get('q', '')
        return context

class TicketCreateView(CreateView):
    model = Ticket
    fields = ["titulo", "email_contacto", "prioridad", "estado", "descripcion"]
    template_name = "tickets/ticket_form.html"
    success_url = reverse_lazy("ticket_list")
    
    def form_valid(self, form):
        messages.success(self.request, "¡Ticket creado exitosamente!")
        return super().form_valid(form)

class TicketUpdateView(UpdateView):
    model = Ticket
    fields = ["titulo", "email_contacto", "prioridad", "estado", "descripcion"]
    template_name = "tickets/ticket_form.html"
    success_url = reverse_lazy("ticket_list")
    
    def form_valid(self, form):
        messages.success(self.request, "¡Ticket actualizado correctamente!")
        return super().form_valid(form)

class TicketDeleteView(DeleteView):
    model = Ticket
    template_name = "tickets/ticket_confirm_delete.html"
    success_url = reverse_lazy("ticket_list")
    
    def delete(self, request, *args, **kwargs):
        messages.success(self.request, "¡Ticket eliminado!")
        return super().delete(request, *args, **kwargs)

def dashboard(request):
    total_tickets = Ticket.objects.count()
    por_estado = Ticket.objects.values('estado').annotate(total=Count('estado'))
    por_prioridad = Ticket.objects.values('prioridad').annotate(total=Count('prioridad'))
    
    
    estado_nombres = dict(Ticket.ESTADO_CHOICES)
    prioridad_nombres = dict(Ticket.PRIORIDAD_CHOICES)
    
    for item in por_estado:
        item['estado'] = estado_nombres.get(item['estado'], item['estado'])
    
    for item in por_prioridad:
        item['prioridad'] = prioridad_nombres.get(item['prioridad'], item['prioridad'])
    
    context = {
        'total_tickets': total_tickets,
        'por_estado': por_estado,
        'por_prioridad': por_prioridad,
    }
    return render(request, 'tickets/dashboard.html', context)