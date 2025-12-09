from django.contrib.auth.models import User
from django.views.generic.detail import DetailView
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import update_session_auth_hash
from django.db.models import Avg
from profilepage.models import Profile, Review

class UserProfileView(DetailView):
    model = User
    slug_field = "username"
    template_name = "profilepage.html"
    context_object_name = "profile_user"
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        profile_user = self.object
        user_listings = profile_user.listings.all().order_by('-created_at')
        context['user_listings'] = user_listings
        context['is_own_profile'] = self.request.user == profile_user
        
        # Add review data
        reviews = Review.objects.filter(reviewed_user=profile_user)
        context['reviews'] = reviews
        context['review_count'] = reviews.count()
        context['avg_rating'] = reviews.aggregate(Avg('rating'))['rating__avg']
        
        # Check if current user has already reviewed this profile
        if self.request.user.is_authenticated and self.request.user != profile_user:
            context['user_review'] = Review.objects.filter(
                reviewer=self.request.user,
                reviewed_user=profile_user
            ).first()
        else:
            context['user_review'] = None
        
        return context


@login_required
def add_review(request, username):
    reviewed_user = get_object_or_404(User, username=username)
    
    # Can't review yourself
    if request.user == reviewed_user:
        messages.error(request, "You can't review yourself!")
        return redirect('profile_by_username', slug=username)
    
    # Check if already reviewed
    existing_review = Review.objects.filter(
        reviewer=request.user, 
        reviewed_user=reviewed_user
    ).first()
    
    if request.method == 'POST':
        rating = request.POST.get('rating')
        comment = request.POST.get('comment', '').strip()
        
        if not rating:
            messages.error(request, 'Please select a rating.')
            return redirect('add_review', username=username)
        
        if existing_review:
            existing_review.rating = int(rating)
            existing_review.comment = comment
            existing_review.save()
            messages.success(request, 'Your review has been updated!')
        else:
            Review.objects.create(
                reviewer=request.user,
                reviewed_user=reviewed_user,
                rating=int(rating),
                comment=comment
            )
            messages.success(request, 'Your review has been submitted!')
        
        return redirect('profile_by_username', slug=username)
    
    return render(request, 'add_review.html', {
        'reviewed_user': reviewed_user,
        'existing_review': existing_review
    })


@login_required
def delete_review(request, username):
    reviewed_user = get_object_or_404(User, username=username)
    review = get_object_or_404(Review, reviewer=request.user, reviewed_user=reviewed_user)
    
    if request.method == 'POST':
        review.delete()
        messages.success(request, 'Your review has been deleted.')
    
    return redirect('profile_by_username', slug=username)


@login_required
def edit_profile(request):
    user = request.user
    
    # Get or create the user's profile
    profile, created = Profile.objects.get_or_create(user=user)
    
    if request.method == 'POST':
        # Get form data
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        bio = request.POST.get('bio', '').strip()
        current_password = request.POST.get('current_password', '')
        new_password = request.POST.get('new_password', '')
        confirm_password = request.POST.get('confirm_password', '')
        pfp = request.FILES.get('pfp')
        
        # Validate and update basic info
        try:
            # Check if username is taken by another user
            if username != user.username and User.objects.filter(username=username).exists():
                messages.error(request, 'Username already taken.')
                return render(request, 'editprofile.html', {'profile': profile})
            
            user.username = username
            user.email = email
            
            # Update profile with bio and pfp
            profile.bio = bio
            if pfp:
                profile.pfp = pfp
            profile.save()
            
            # Handle password change (only if all password fields are filled)
            if current_password and new_password and confirm_password:
                if not user.check_password(current_password):
                    messages.error(request, 'Current password is incorrect.')
                    return render(request, 'editprofile.html', {'profile': profile})
                
                if new_password != confirm_password:
                    messages.error(request, 'New passwords do not match.')
                    return render(request, 'editprofile.html', {'profile': profile})
                
                if len(new_password) < 8:
                    messages.error(request, 'Password must be at least 8 characters.')
                    return render(request, 'editprofile.html', {'profile': profile})
                
                user.set_password(new_password)
                update_session_auth_hash(request, user)  # Keep user logged in after password change
            
            user.save()
            messages.success(request, 'Profile updated successfully!')
            return redirect('profile_by_username', slug=user.username)
            
        except Exception as e:
            messages.error(request, f'Error updating profile: {str(e)}')
            return render(request, 'editprofile.html', {'profile': profile})
    
    # Pass profile to template for GET requests
    return render(request, 'editprofile.html', {'profile': profile})