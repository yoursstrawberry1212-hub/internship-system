from rest_framework import generics
from rest_framework.permissions import IsAuthenticated

from .models import InternshipRequest
from .serializers import InternshipRequestSerializer


class InternshipRequestListCreateView(generics.ListCreateAPIView):

    serializer_class = InternshipRequestSerializer
    permission_classes = [IsAuthenticated]

    # Challenge B: Filter by status
    def get_queryset(self):

        queryset = InternshipRequest.objects.all()

        status = self.request.query_params.get('status')

        if status:
            queryset = queryset.filter(status__iexact=status)

        return queryset

    def perform_create(self, serializer):
        serializer.save(student=self.request.user)


class InternshipRequestDetailView(generics.RetrieveUpdateDestroyAPIView):

    queryset = InternshipRequest.objects.all()
    serializer_class = InternshipRequestSerializer
    permission_classes = [IsAuthenticated]
