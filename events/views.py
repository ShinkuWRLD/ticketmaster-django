import os
from datetime import datetime
from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render
import requests

from .forms import CommentForm
from .models import Comment

API_KEY = os.getenv('TICKETMASTER_API_KEY', 'CYfNJR5SAL2qeXj6giGtrUpIcDWmZtqa')
SEARCH_URL = 'https://app.ticketmaster.com/discovery/v2/events.json'
SINGLE_EVENT_URL = 'https://app.ticketmaster.com/discovery/v2/events/{}.json'


def pick_best_img(images):
    best = None
    max_px = 0
    for img in images:
        px = img.get('width', 0) * img.get('height', 0)
        if px > max_px:
            max_px = px
            best = img.get('url')
    return best


def fmt_time(raw_time):
    if not raw_time:
        return 'TBA'
    try:
        dt = datetime.strptime(raw_time[:5], '%H:%M')
        return dt.strftime('%-I:%M %p')
    except ValueError:
        return 'TBA'


def fmt_date(raw_date):
    if not raw_date:
        return 'TBA'
    try:
        return datetime.strptime(raw_date, '%Y-%m-%d').strftime('%a %b %d %Y')
    except ValueError:
        return 'TBA'


def make_event_dict(raw):
    start = raw.get('dates', {}).get('start', {})
    venues = raw.get('_embedded', {}).get('venues') or []
    v = venues[0] if venues else {}

    return {
        'id': raw.get('id'),
        'name': raw.get('name'),
        'image': pick_best_img(raw.get('images', [])),
        'date': fmt_date(start.get('localDate')),
        'time': fmt_time(start.get('localTime')),
        'venue': v.get('name'),
        'address': v.get('address', {}).get('line1'),
        'city': v.get('city', {}).get('name'),
        'state': v.get('state', {}).get('name'),
        'url': raw.get('url'),
    }


def fetch_event(event_id):
    try:
        res = requests.get(
            SINGLE_EVENT_URL.format(event_id),
            params={'apikey': API_KEY},
            timeout=10,
        )
        res.raise_for_status()
        return make_event_dict(res.json())
    except requests.exceptions.RequestException as err:
        print('Ticketmaster lookup error:', err)
        return None


def check_search(request):
    events = []
    if 'genre' not in request.GET and 'city' not in request.GET:
        return render(request, 'events/index.html', {'events': events})

    genre = request.GET.get('genre', '').strip()
    city = request.GET.get('city', '').strip()
    ctx = {'events': events, 'genre': genre, 'city': city}

    if not genre or not city:
        ctx['error'] = 'Please enter both a genre and a city.'
        return render(request, 'events/index.html', ctx)

    request.session['last_search'] = {'genre': genre, 'city': city}

    try:
        res = requests.get(
            SEARCH_URL,
            params={
                'apikey': API_KEY,
                'classificationName': genre,
                'city': city,
                'sort': 'date,asc',
            },
            timeout=10,
        )
        res.raise_for_status()
        payload = res.json()
    except requests.exceptions.RequestException as err:
        print('Ticketmaster search error:', err)
        ctx['error'] = 'Could not reach Ticketmaster. Please try again.'
        return render(request, 'events/index.html', ctx)

    raw_events = payload.get('_embedded', {}).get('events', [])
    events = [make_event_dict(item) for item in raw_events]
    ctx['events'] = events
    ctx['searched'] = True
    return render(request, 'events/index.html', ctx)


def event_comments(request, event_id):
    event = fetch_event(event_id)
    comments = Comment.objects.filter(event_id=event_id)
    form = CommentForm(request.POST or None)

    if form.is_valid():
        fallback = comments.first()
        if event:
            title = event['name']
        elif fallback:
            title = fallback.event_name
        else:
            title = 'Unknown event'

        form.instance.event_id = event_id
        form.instance.event_name = title
        form.save()
        messages.success(request, 'Comment added.')
        return redirect('event_comments', event_id=event_id)

    return render(
        request,
        'events/event_comments.html',
        {
            'event': event,
            'event_id': event_id,
            'comments': comments,
            'form': form,
            'last_search': request.session.get('last_search'),
        },
    )


def update_comment(request, id):
    comment = get_object_or_404(Comment, id=id)
    form = CommentForm(request.POST or None, instance=comment)
    if form.is_valid():
        form.save()
        messages.success(request, 'Comment updated.')
        return redirect('event_comments', event_id=comment.event_id)
    return render(request, 'events/update_comment.html', {'form': form, 'comment': comment})


def delete_comment(request, id):
    comment = get_object_or_404(Comment, id=id)
    if request.method == 'POST':
        eid = comment.event_id
        comment.delete()
        messages.success(request, 'Comment deleted.')
        return redirect('event_comments', event_id=eid)
    return render(request, 'events/delete_comment.html', {'comment': comment})


def all_comments(request):
    return render(
        request,
        'events/all_comments.html',
        {'comments': Comment.objects.all()},
    )