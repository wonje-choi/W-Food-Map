import { OnInit } from '@angular/core';
import { Service } from '@wiz/libs/portal/season/service';

export class Component implements OnInit {
    constructor(public service: Service) { }

    public stats: any = {};
    public categoryStats: any[] = [];

    public async ngOnInit() {
        await this.service.init();
        await this.load();
    }

    public async load() {
        let { code, data } = await wiz.call("overview");
        if (code === 200) {
            this.stats = data;
            this.categoryStats = data.category_stats || [];
        }
        await this.service.render();
    }
}
