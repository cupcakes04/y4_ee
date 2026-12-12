#include "fyp_dynamic_critic/dynamic_obstacle_critic.hpp"

namespace mppi::critics
{

void DynamicObstacleCritic::initialize()
{
  // Params live under FollowPath.DynamicObstacleCritic.* (name_ = "FollowPath.DynamicObstacleCritic").
  auto getParam = parameters_handler_->getParamGetter(name_);
  getParam(cost_power_, "cost_power", 1);
  getParam(cost_weight_, "cost_weight", 0.0f);

  RCLCPP_INFO(
    logger_, "%s ready: enabled=%s cost_weight=%.2f cost_power=%u (M1 shell: adds zero cost)",
    name_.c_str(), enabled_ ? "true" : "false", cost_weight_, cost_power_);
}

void DynamicObstacleCritic::score(CriticData & data)
{
  // The base class reads `enabled` but never checks it: each critic returns early itself.
  if (!enabled_) {
    return;
  }

  // Once only: score() runs at the controller rate, so a plain log here would flood.
  // Rollouts are [batch_size x time_steps] tensors; costs has one entry per rollout.
  RCLCPP_INFO_ONCE(
    logger_, "%s score() called: %zu rollouts x %zu steps, costs size %zu",
    name_.c_str(), data.trajectories.x.shape(0), data.trajectories.x.shape(1),
    data.costs.shape(0));

  // M1: no cost added. M3, stock pattern (constraint_critic.cpp, jazzy):
  //   data.costs += (cost_weight_ * per-rollout person cost)^cost_power_   (weight inside the power)
}

}  // namespace mppi::critics

#include <pluginlib/class_list_macros.hpp>
// Registers the class inside libfyp_dynamic_critic.so under the type named in critics.xml.
PLUGINLIB_EXPORT_CLASS(mppi::critics::DynamicObstacleCritic, mppi::critics::CriticFunction)
