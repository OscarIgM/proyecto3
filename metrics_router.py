from fastapi import APIRouter
from db.mongo import get_mongo

router = APIRouter(prefix="/metrics", tags=["metrics"])


@router.get("/summary")
async def metrics_summary():
    db = get_mongo()

    pipeline = [
        {
            "$group": {
                "_id": None,
                "total_calls": {"$sum": 1},
                "identified": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$pp2_fused.decision", "identified"]},
                            1,
                            0
                        ]
                    }
                },
                "ambiguous": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$pp2_fused.decision", "ambiguous"]},
                            1,
                            0
                        ]
                    }
                },
                "unknown": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$pp2_fused.decision", "unknown"]},
                            1,
                            0
                        ]
                    }
                },
                "avg_score": {"$avg": "$pp2_fused.score"}
            }
        }
    ]

    data = await db.access_logs.aggregate(pipeline).to_list(1)
    return data[0] if data else {}



@router.get("/by-user-type")
async def metrics_by_user_type():
   
    db = get_mongo()

    pipeline = [
        {
            "$group": {
                "_id": "$user_type",
                "count": {"$sum": 1},
                "identified": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$pp2_fused.decision", "identified"]},
                            1,
                            0
                        ]
                    }
                },
                "unknown": {
                    "$sum": {
                        "$cond": [
                            {"$eq": ["$pp2_fused.decision", "unknown"]},
                            1,
                            0
                        ]
                    }
                }
            }
        }
    ]

    return await db.access_logs.aggregate(pipeline).to_list(None)


@router.get("/decisions")
async def metrics_decisions():
    db = get_mongo()

    pipeline = [
        {
            "$group": {
                "_id": "$pp2_fused.decision",
                "count": {"$sum": 1}
            }
        }
    ]

    return await db.access_logs.aggregate(pipeline).to_list(None)



@router.get("/services")
async def metrics_services():
    db = get_mongo()

    pipeline = [
        {
            "$group": {
                "_id": None,
                "pp2_calls": {"$sum": {"$cond": [{"$ifNull": ["$pp2_raw", False]}, 1, 0]}},
                "pp1_calls": {"$sum": {"$cond": [{"$ifNull": ["$pp1_raw", False]}, 1, 0]}},
            }
        }
    ]

    data = await db.access_logs.aggregate(pipeline).to_list(1)
    return data[0] if data else {}
