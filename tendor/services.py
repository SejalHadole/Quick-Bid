from django.utils.timezone import now
from .models import Tender, TenderAward, Bid


def select_winner(tender):

    # prevent duplicate awards
    if TenderAward.objects.filter(tender=tender).exists():
        return

    bids = Bid.objects.filter(tender=tender)

    if not bids.exists():
        # no bids → cancel tender
        tender.status = "CANCELLED"
        tender.save()
        return

    # 🔥 Step 1: get the lowest price
    lowest_price = bids.order_by("bid_price").first().bid_price

    # 🔥 Step 2: get all bids with same lowest price (tie case)
    lowest_bids = bids.filter(bid_price=lowest_price)

    # 🔥 Step 3: tie-breaker logic
    if lowest_bids.count() == 1:
        winning_bid = lowest_bids.first()
    else:
        # 🧠 Tie-breaker rules (you can change priority)

        # Rule 1: highest experience wins
        highest_experience = lowest_bids.order_by("-experience_years").first().experience_years
        filtered = lowest_bids.filter(experience_years=highest_experience)

        if filtered.count() == 1:
            winning_bid = filtered.first()
        else:
            # Rule 2: earliest bid wins (first submitted)
            winning_bid = filtered.order_by("created_at").first()

    # 🔥 Step 4: mark winner
    winning_bid.bid_status = "WINNER"
    winning_bid.save()

    # 🔥 Step 5: create award
    TenderAward.objects.create(
        tender=tender,
        winning_bid=winning_bid,
        vendor=winning_bid.vendor,
        award_amount=winning_bid.bid_price
    )

    # 🔥 Step 6: update tender
    tender.status = "AWARDED"
    tender.save()


def process_tender(tender):

    # already processed → skip
    if tender.status != "OPEN":
        return

    # only process if expired
    if tender.submission_deadline > now():
        return

    # 🔥 Step 1: close tender
    tender.status = "CLOSED"
    tender.save()

    # 🔥 Step 2: directly select winner (no evaluation now)
    select_winner(tender)


def process_expired_tenders():

    tenders = Tender.objects.filter(status="OPEN")

    for tender in tenders:
        process_tender(tender)