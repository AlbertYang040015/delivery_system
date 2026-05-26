class SessionManager:
    def __init__(self):
        self.active_user = None
        self.role_permissions = {
            "区域调度员": ["m1_order_dispatch", "m2_route_opt", "m4_rider_status", "m6_eta_predict"],
            "系统管理员": [
                "m1_order_dispatch", "m2_route_opt", "m3_geo_fence", "m4_rider_status",
                "m5_rush_hour", "m6_eta_predict", "m7_subsidy_calc", "m8_capacity_alert",
                "m9_station_load", "m10_history_track"
            ],
            "运力审计员": ["m1_order_dispatch", "m9_station_load", "m10_history_track"]
        }

    def establish_session(self, user_info: dict):
        if not user_info or "username" not in user_info or "role" not in user_info:
            raise SecurityException("非法会话凭证注入失败")
        self.active_user = user_info

    def terminate_session(self):
        self.active_user = None

    def evaluate_access(self, module_key: str) -> bool:
        if not self.active_user:
            return False
        user_role = self.active_user.get("role", "")
        allowed_modules = self.role_permissions.get(user_role, [])
        return module_key in allowed_modules

class SecurityException(Exception):
    pass