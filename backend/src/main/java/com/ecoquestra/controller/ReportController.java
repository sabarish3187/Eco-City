package com.ecoquestra.controller;
import com.ecoquestra.entity.PollutionReport;import com.ecoquestra.repository.ReportRepository;import com.ecoquestra.service.ReportService;import org.springframework.security.core.Authentication;import org.springframework.web.bind.annotation.*;import org.springframework.web.multipart.MultipartFile;import java.util.*;
@RestController @RequestMapping("/api/reports") public class ReportController{
 private final ReportService service;private final ReportRepository repo;public ReportController(ReportService s,ReportRepository r){service=s;repo=r;}
 @PostMapping(consumes="multipart/form-data")public PollutionReport create(Authentication a,@RequestParam String description,@RequestParam double latitude,@RequestParam double longitude,@RequestParam MultipartFile image)throws Exception{return service.create(a.getName(),description,latitude,longitude,image);}
 @GetMapping public List<PollutionReport> all(){return service.all();}
 @GetMapping("/my-reports")public List<PollutionReport> mine(Authentication a){return service.mine(a.getName());}
 @GetMapping("/map")public List<PollutionReport> map(){return service.all().stream().filter(r->!"RESOLVED".equals(r.status)).toList();}
 @GetMapping("/{id}")public PollutionReport one(@PathVariable Long id){return repo.findById(id).orElseThrow();}
}