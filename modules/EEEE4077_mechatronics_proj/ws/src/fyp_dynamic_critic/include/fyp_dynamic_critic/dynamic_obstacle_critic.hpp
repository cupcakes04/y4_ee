#ifndef FYP_DYNAMIC_CRITIC__DYNAMIC_OBSTACLE_CRITIC_HPP_
#define FYP_DYNAMIC_CRITIC__DYNAMIC_OBSTACLE_CRITIC_HPP_

#include "nav2_mppi_controller/critic_function.hpp"

// Must sit in mppi::critics: Jazzy's CriticManager::getFullName() prepends "mppi::critics::"
// to every name in the `critics:` list [L16].
namespace mppi::critics
{

/**
 * DynamicObstacleCritic
 * M1 step 5: zero-cost shell. Loads, reads its params, logs the rollout shape once.
 * M3: adds cost to rollouts that pass near a tracked person's predicted path (P).
 */
class DynamicObstacleCritic : public CriticFunction
{
public:
  // Called once by on_configure(), after the base class has read `enabled`.
  void initialize() override;

  // Called every control cycle (20 Hz) with all sampled rollouts; adds to data.costs.
  void score(CriticData & data) override;

protected:
  unsigned int cost_power_{1};
  float cost_weight_{0.0f};
};

}  // namespace mppi::critics

#endif  // FYP_DYNAMIC_CRITIC__DYNAMIC_OBSTACLE_CRITIC_HPP_
