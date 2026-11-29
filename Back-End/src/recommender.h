/// @file recommender.h
/// @brief Filters and ranks the activities that fit a user's time and location.

#pragma once

#include <optional>
#include <vector>

#include "activity.h"
#include "location.h"
#include "schedule.h"

namespace bib
{
    struct RecommenderConfig
    {
        GeoPoint campusCentre{44.22816, -76.49585}; // Stauffer Library
        int maxWalkFromCampus = 30;  // MVP is walking-only: drop anything farther than this
        int openEndedFrom = 120;     // "2+ hours" in the UI sends 120
        int openEndedBudget = 180;   // ...which we treat as this many minutes
    };

    struct Query
    {
        int minutes;            // how long the user has, including getting to the next stop
        const Location* from;   // where they are now
        LocalTime now;
        const Location* to = nullptr; // next class; null + no until = round trip back to `from`
        std::optional<Minute> until = std::nullopt; // free-period deadline; with no `to`, one-way (no return walk)
        int arrivalBuffer = 0;                  // minutes to arrive before `until`
    };

    /// One activity that fits, with the plan worked out.
    struct Suggestion
    {
        const Activity* activity;
        int walk;        // minutes walking to the activity
        int walkAfter;   // minutes walking to the next class, or back to `from`
        int wait;        // minutes between arriving and starting (events that haven't begun)
        Minute startsAt; // local clock time the user starts the activity
        TimeRange window; // the opening range used
        int total;       // walk there + wait + activity + walk after
        int budget;      // minutes the user had (after "2+ hours" is expanded)
    };

    /// Filters and ranks activities. Holds its data immutably, so one instance
    /// can serve concurrent requests without locking.
    class Recommender
    {
      public:
        Recommender(std::vector<Activity> activities, RecommenderConfig config = {});

        /// Activities that fit, best first.
        std::vector<Suggestion> recommend(const Query& query) const;

        const std::vector<Activity>& activities() const { return activities_; }

      private:
        std::optional<Suggestion> evaluate(const Activity& activity, const Query& query, int budget) const;

        std::vector<Activity> activities_;
        RecommenderConfig config_;
    };
}
