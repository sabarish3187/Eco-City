package com.ecoquestra.controller;
import com.ecoquestra.entity.*;import com.ecoquestra.repository.*;import org.springframework.web.bind.annotation.*;import org.springframework.security.core.Authentication;import java.util.*;
@RestController @RequestMapping("/api/authority") public class AuthorityController{
 private final ReportRepository reports;private final UserRepository users;private final TaskRepository tasks;
 public AuthorityController(ReportRepository r,UserRepository u,TaskRepository t){reports=r;users=u;tasks=t;}
 @GetMapping("/dashboard")public Map<String,Long> dashboard(){return Map.of("totalReports",reports.count(),"openReports",reports.countByStatus("REPORTED"),"criticalReports",reports.countByPriorityLevel("CRITICAL"),"resolvedReports",reports.countByStatus("RESOLVED"));}
 @GetMapping("/alerts")public List<PollutionReport> alerts(){return reports.findAllByOrderByCreatedAtDesc().stream().filter(r->r.priorityScore>=45).toList();}
 public record AssignRequest(Long reportId,String teamEmail){}
 @PostMapping("/tasks")public CleanupTask assign(@RequestBody AssignRequest req){var report=reports.findById(req.reportId()).orElseThrow();var team=users.findByEmail(req.teamEmail()).orElseThrow(()->new IllegalArgumentException("Team user not found"));if(team.role!=AppUser.Role.TEAM)throw new IllegalArgumentException("Selected account is not a cleanup team");return tasks.save(new CleanupTask(report,team));}
}